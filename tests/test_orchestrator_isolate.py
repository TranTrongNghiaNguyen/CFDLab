from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.orchestrator.backend import CommandBackend
from cfdlab.orchestrator.isolate import case_backends, plan_case


def _backend(name: str, command: tuple[str, ...], cwd: Path | None = None) -> CommandBackend:
    return CommandBackend(name, command, cwd)


def test_each_case_gets_its_own_working_directory(tmp_path: Path) -> None:
    backend = _backend("solver", ("SU2_CFD", "case.cfg"), tmp_path)

    first = plan_case({"solver": backend}, {}, tmp_path, "polar", "case_0000")
    second = plan_case({"solver": backend}, {}, tmp_path, "polar", "case_0001")

    assert first.root != second.root
    assert first.backends["solver"].cwd == first.root
    assert second.backends["solver"].cwd == second.root


def test_case_directories_live_under_the_project_run_folder(tmp_path: Path) -> None:
    plan = plan_case({"solver": _backend("solver", ("echo",), tmp_path)}, {}, tmp_path, "polar", "case_0000")

    assert plan.root == tmp_path / "runs" / "polar" / "case_0000"
    assert plan.root.is_dir()


def test_input_files_named_by_the_command_are_copied_into_the_case(tmp_path: Path) -> None:
    """An external program must find the inputs it opens by relative name."""

    (tmp_path / "airfoil.geo").write_text("Point(1) = {0, 0, 0};\n", encoding="utf-8")
    backend = _backend("mesher", ("gmsh", "airfoil.geo", "-2"), tmp_path)

    plan = plan_case({"mesher": backend}, {}, tmp_path, "polar", "case_0000")

    assert (plan.root / "airfoil.geo").read_text(encoding="utf-8") == "Point(1) = {0, 0, 0};\n"


def test_generated_output_is_not_copied_into_the_case(tmp_path: Path) -> None:
    """Only what exists is staged, so a fresh case starts without stale results."""

    backend = _backend("mesher", ("gmsh", "-o", "mesh.su2"), tmp_path)

    plan = plan_case({"mesher": backend}, {}, tmp_path, "polar", "case_0000")

    assert not (plan.root / "mesh.su2").exists()


def test_staging_follows_the_rendered_command_not_the_template(tmp_path: Path) -> None:
    (tmp_path / "wing.geo").write_text("wing\n", encoding="utf-8")
    backend = _backend("mesher", ("gmsh", "{geometry.file}"), tmp_path)

    plan = plan_case({"mesher": backend}, {"geometry": {"file": "wing.geo"}}, tmp_path, "polar", "case_0000")

    assert (plan.root / "wing.geo").is_file()


def test_a_backend_subdirectory_layout_is_preserved(tmp_path: Path) -> None:
    """``cwd = "solve"`` must stay a subfolder, or relative paths inside break."""

    (tmp_path / "solve").mkdir()
    backend = _backend("solver", ("SU2_CFD", "case.cfg"), tmp_path / "solve")

    plan = plan_case({"solver": backend}, {}, tmp_path, "polar", "case_0000")

    assert plan.backends["solver"].cwd == plan.root / "solve"


def test_directory_of_reports_where_a_backend_ran(tmp_path: Path) -> None:
    (tmp_path / "solve").mkdir()
    plan = plan_case({"solver": _backend("solver", ("echo",), tmp_path / "solve")}, {}, tmp_path, "polar", "case_0000")

    assert plan.directory_of("solver") == plan.root / "solve"
    assert plan.directory_of("absent") == plan.root
    assert plan.directory_of(None) == plan.root


def test_a_cwd_outside_the_project_is_not_relocated_under_the_case(tmp_path: Path) -> None:
    """A deliberate scratch directory must not be silently moved."""

    outside = tmp_path / "scratch"
    outside.mkdir()
    project = tmp_path / "project"
    project.mkdir()

    isolated = case_backends({"solver": _backend("solver", ("echo",), outside)}, {}, project, project / "runs" / "r" / "c")

    assert isolated["solver"].cwd == (project / "runs" / "r" / "c").resolve()


def test_isolation_keeps_the_original_backends_untouched(tmp_path: Path) -> None:
    backend = _backend("solver", ("SU2_CFD", "case.cfg"), tmp_path)

    plan_case({"solver": backend}, {}, tmp_path, "polar", "case_0000")

    assert backend.cwd == tmp_path


def test_missing_template_value_is_reported_not_swallowed(tmp_path: Path) -> None:
    from cfdlab.orchestrator.backend import BackendConfigurationError

    backend = _backend("mesher", ("gmsh", "{geometry.file}"), tmp_path)

    with pytest.raises(BackendConfigurationError):
        plan_case({"mesher": backend}, {}, tmp_path, "polar", "case_0000")
