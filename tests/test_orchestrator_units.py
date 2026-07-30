from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.orchestrator.cli import _dispatch, _doctor, _units
from cfdlab.orchestrator.config import ProjectConfigurationError, load_project_config
from cfdlab.orchestrator.units import UnitError, build_units, convert, dimension_of
from cfdlab.orchestrator.watch import AutoReloader, ProjectWatcher

_ECHO_PROJECT = """
[parameters.geometry]
chord = 1.0

[parameters.solve]
aoa = 2.0
pressure = 101325.0

[backends.solver]
command = ["sh", "-c", 'echo "chord {geometry.chord} aoa {solve.aoa}"']

[workflow]
solve = "solver"

[units]
"geometry.chord" = { unit = "m", min = 0.0 }
"solve.aoa" = { unit = "deg", min = -20.0, max = 20.0 }
"solve.pressure" = "Pa"
"""


def _watcher(tmp_path: Path, body: str = _ECHO_PROJECT) -> ProjectWatcher:
    project = tmp_path / "project.toml"
    project.write_text(body, encoding="utf-8")
    return ProjectWatcher(load_project_config(project))


def _set(watcher: ProjectWatcher, *tokens: str) -> None:
    _dispatch(watcher, AutoReloader(watcher), ["set", *tokens])


def test_length_units_convert_to_the_declared_unit() -> None:
    assert convert(250.0, "mm", "m") == pytest.approx(0.25)
    assert convert(1.0, "ft", "in") == pytest.approx(12.0)


def test_temperature_conversion_is_affine_not_a_bare_factor() -> None:
    """20 degC is 293.15 K. A pure scale factor would send 20 K to the solver."""

    assert convert(20.0, "degC", "K") == pytest.approx(293.15)
    assert convert(293.15, "K", "degC") == pytest.approx(20.0)


def test_converting_across_dimensions_is_refused() -> None:
    with pytest.raises(UnitError, match="Cannot convert"):
        convert(1.0, "deg", "m")


def test_an_unknown_unit_is_named_in_the_error() -> None:
    with pytest.raises(UnitError, match="furlong"):
        dimension_of("furlong")


def test_a_project_without_a_units_section_still_loads(tmp_path: Path) -> None:
    watcher = _watcher(
        tmp_path,
        """
[parameters.mesh]
size = 0.1

[backends.solver]
command = ["echo", "solve"]

[workflow]
solve = "solver"
""",
    )

    assert watcher.config.units.declared == ()
    assert watcher.config.units.issues(watcher.engine.parameters) == []


def test_declared_units_are_parsed_with_bounds(tmp_path: Path) -> None:
    units = _watcher(tmp_path).config.units

    assert units.declared == ("geometry.chord", "solve.aoa", "solve.pressure")
    assert units.spec("solve.aoa").unit == "deg"
    assert units.spec("solve.aoa").maximum == pytest.approx(20.0)
    assert units.spec("solve.pressure").unit == "Pa"


def test_an_unknown_unit_in_the_project_file_is_a_configuration_error(tmp_path: Path) -> None:
    project = tmp_path / "project.toml"
    project.write_text(
        """
[backends.solver]
command = ["echo", "solve"]

[workflow]
solve = "solver"

[units]
"solve.aoa" = "degrees"
""",
        encoding="utf-8",
    )

    with pytest.raises(ProjectConfigurationError, match="Unknown unit"):
        load_project_config(project)


def test_a_value_outside_the_declared_range_is_reported(tmp_path: Path) -> None:
    watcher = _watcher(tmp_path)
    watcher.engine.parameters["solve"]["aoa"] = 45.0

    issues = watcher.config.units.issues(watcher.engine.parameters)

    assert len(issues) == 1
    assert "above the declared maximum" in issues[0]


def test_doctor_flags_an_out_of_range_parameter(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A wrong unit never fails the run, so the pre-flight check must catch it."""

    watcher = _watcher(tmp_path)
    watcher.engine.parameters["geometry"]["chord"] = -1.0

    _doctor(watcher)

    assert "[units] geometry.chord" in capsys.readouterr().out


def test_set_converts_an_entered_unit_into_the_project_unit(tmp_path: Path) -> None:
    watcher = _watcher(tmp_path)

    _set(watcher, "geometry.chord", "250", "mm")

    assert watcher.engine.parameters["geometry"]["chord"] == pytest.approx(0.25)


def test_set_refuses_a_value_from_the_wrong_dimension(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    watcher = _watcher(tmp_path)

    _set(watcher, "geometry.chord", "250", "deg")

    assert "Cannot convert" in capsys.readouterr().out
    assert watcher.engine.parameters["geometry"]["chord"] == pytest.approx(1.0)


def test_set_refuses_a_value_outside_the_declared_range(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Burning a long solver run on a value the project called impossible is waste."""

    watcher = _watcher(tmp_path)

    _set(watcher, "solve.aoa", "45")

    assert "above the declared maximum" in capsys.readouterr().out
    assert watcher.engine.parameters["solve"]["aoa"] == pytest.approx(2.0)


def test_set_without_a_unit_keeps_working_as_a_plain_number(tmp_path: Path) -> None:
    watcher = _watcher(tmp_path)

    _set(watcher, "solve.aoa", "4.0")

    assert watcher.engine.parameters["solve"]["aoa"] == pytest.approx(4.0)


def test_a_unit_on_an_undeclared_parameter_is_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Silently ignoring the unit would let a wrong number reach the solver."""

    watcher = _watcher(tmp_path)

    _set(watcher, "solve.cfl", "5", "mm")

    assert "no [units] declaration" in capsys.readouterr().out


def test_units_command_lists_declarations_with_live_values(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    watcher = _watcher(tmp_path)

    _units(watcher)

    output = capsys.readouterr().out
    assert "geometry.chord = 1.0 m  [0, +inf]" in output
    assert "solve.aoa = 2.0 deg  [-20, 20]" in output


def test_a_declared_parameter_that_is_not_set_is_reported(tmp_path: Path) -> None:
    """A renamed parameter would otherwise leave a declaration checking nothing."""

    units = build_units({"units": {"solve.mach": "-"}})

    assert units.issues({"solve": {"aoa": 2.0}}) == ["solve.mach is declared in [units] but not set in [parameters]."]


def test_min_above_max_is_refused_at_load_time() -> None:
    with pytest.raises(UnitError, match="min above max"):
        build_units({"units": {"solve.aoa": {"unit": "deg", "min": 10.0, "max": -10.0}}})


def test_a_non_numeric_declared_parameter_is_reported() -> None:
    units = build_units({"units": {"mesh.size": "m"}})

    issues = units.issues({"mesh": {"size": "fine"}})

    assert issues == ["mesh.size must be a number in m, got 'fine'."]
