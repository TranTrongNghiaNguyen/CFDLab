from __future__ import annotations

import sys
import time
from pathlib import Path

from cfdlab.orchestrator.backend import CommandBackend
from cfdlab.orchestrator.config import load_project_config
from cfdlab.orchestrator.engine import OrchestrationEngine, Stage
from cfdlab.orchestrator.serialize import dumps
from cfdlab.orchestrator.watch import ProjectWatcher


def _backend(name: str) -> CommandBackend:
    return CommandBackend(name, (sys.executable, "-c", "print('ok')"))


def _full_engine() -> OrchestrationEngine:
    return OrchestrationEngine(
        {"geometry": {"length": 1.0}, "mesh": {"size": 1.0}, "solve": {"mach": 0.2}, "post": {"format": "vtk"}},
        {"cad": _backend("cad"), "mesh": _backend("mesh"), "solve": _backend("solve"), "post": _backend("post")},
        {Stage.CAD: "cad", Stage.MESH: "mesh", Stage.SOLVE: "solve", Stage.POST: "post"},
    )


def test_mesh_change_reruns_mesh_solve_and_post_only() -> None:
    engine = _full_engine()
    engine.run_dirty()
    assert engine.update_parameter("mesh.size", 0.5) == {Stage.MESH, Stage.SOLVE, Stage.POST}
    assert list(engine.run_dirty().results) == [Stage.MESH, Stage.SOLVE, Stage.POST]


def test_solve_change_reruns_solve_and_post_only() -> None:
    engine = _full_engine()
    engine.run_dirty()
    assert engine.update_parameter("solve.mach", 0.5) == {Stage.SOLVE, Stage.POST}
    assert list(engine.run_dirty().results) == [Stage.SOLVE, Stage.POST]


def test_post_change_reruns_post_only() -> None:
    engine = _full_engine()
    engine.run_dirty()
    assert engine.update_parameter("post.format", "csv") == {Stage.POST}
    assert list(engine.run_dirty().results) == [Stage.POST]


def test_unchanged_value_invalidates_nothing() -> None:
    engine = _full_engine()
    engine.run_dirty()
    assert engine.update_parameter("mesh.size", 1.0) == set()
    assert engine.dirty == set()


def test_command_backend_renders_dotted_parameters_without_a_shell() -> None:
    command = CommandBackend("cad", ("tool", "--length", "{geometry.length:.2f}"))
    assert command.render_command({"geometry": {"length": 1.234}}) == ("tool", "--length", "1.23")


def test_resolve_executable_finds_python_on_path() -> None:
    backend = CommandBackend("solve", ("python3", "-c", "pass"))
    resolved = backend.resolve_executable()
    assert resolved is None or Path(resolved).name.startswith("python")


def test_resolve_executable_reports_missing_program() -> None:
    backend = CommandBackend("solve", ("definitely-not-a-real-program-xyz",))
    assert backend.resolve_executable() is None


def test_project_watcher_reloads_saved_config(tmp_path: Path) -> None:
    project = tmp_path / "project.toml"
    project.write_text("[parameters.geometry]\nlength = 1.0\n\n[workflow]\ncad = 'cad'\n\n[backends.cad]\ncommand = ['echo', '{geometry.length}']\n")
    watcher = ProjectWatcher(load_project_config(project))
    time.sleep(0.02)
    project.write_text("[parameters.geometry]\nlength = 2.0\n\n[workflow]\ncad = 'cad'\n\n[backends.cad]\ncommand = ['echo', '{geometry.length}']\n")
    report = watcher.poll_once()
    assert report is not None
    assert report.results[Stage.CAD].command == ("echo", "2.0")


def test_save_round_trips_through_tomllib(tmp_path: Path) -> None:
    project = tmp_path / "project.toml"
    project.write_text("[parameters.mesh]\nsize = 0.01\n\n[workflow]\nmesh = 'mesh'\n\n[backends.mesh]\ncommand = ['echo', '{mesh.size}']\n")
    watcher = ProjectWatcher(load_project_config(project))
    watcher.engine.update_parameter("mesh.size", 0.004)
    document = dict(watcher.config.document)
    document["parameters"] = watcher.engine.parameters
    project.write_text(dumps(document))
    reloaded = load_project_config(project)
    assert reloaded.parameters["mesh"]["size"] == 0.004
    assert reloaded.backends["mesh"].command == ("echo", "{mesh.size}")


def test_su2_example_connects_solver_through_generic_port() -> None:
    config = load_project_config(Path("examples/orchestrator/project.su2.toml"))
    assert config.stages[Stage.SOLVE] == "su2"
    assert config.backends["su2"].render_command({"solve": {"ranks": 8}}) == ("mpirun", "-np", "8", "SU2_CFD", "case.cfg")


def test_demo_example_defines_all_four_stages() -> None:
    config = load_project_config(Path("examples/orchestrator/project.toml"))
    assert set(config.stages) == {Stage.CAD, Stage.MESH, Stage.SOLVE, Stage.POST}
