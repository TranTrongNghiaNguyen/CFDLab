from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.orchestrator.cli import _optimize
from cfdlab.orchestrator.config import load_project_config
from cfdlab.orchestrator.plan import PlanError, build_optimize
from cfdlab.orchestrator.watch import ProjectWatcher

# A stand-in solver with a known minimum: drag is a parabola whose lowest point
# sits at twist = 3.0. The optimizer must find that, not merely improve.
_PARABOLA_SOLVER = """import sys
t = float(sys.argv[1])
open("history.csv", "w").write("CD\\n%.12f\\n" % (0.01 + 0.001 * (t - 3.0) ** 2))
"""


def _project(tmp_path: Path, body: str) -> ProjectWatcher:
    project = tmp_path / "project.toml"
    project.write_text(body, encoding="utf-8")
    return ProjectWatcher(load_project_config(project))


def _parabola_project(tmp_path: Path, optimize_section: str) -> ProjectWatcher:
    (tmp_path / "solver.py").write_text(_PARABOLA_SOLVER, encoding="utf-8")
    return _project(
        tmp_path,
        """
[parameters.geometry]
twist = 0.0

[backends.solver]
command = ["python3", "solver.py", "{geometry.twist}"]

[workflow]
solve = "solver"

[[metrics]]
name = "CD"
source = "history.csv"
column = "CD"
"""
        + optimize_section,
    )


_GRID = """
[optimize]
metric = "CD"
goal = "minimize"
method = "grid_search"

[[optimize.factor]]
path = "geometry.twist"
values = [0.0, 1.5, 3.0, 4.5]
"""

_DESCENT = """
[optimize]
metric = "CD"
goal = "minimize"
method = "coordinate_descent"
max_evaluations = 40
min_step = 0.01

[[optimize.factor]]
path = "geometry.twist"
low = 0.0
high = 6.0
"""


def test_optimize_section_defaults_the_method_to_the_declared_factor_kind() -> None:
    discrete = build_optimize({"optimize": {"metric": "CD", "factor": [{"path": "a", "values": [1, 2]}]}})
    continuous = build_optimize({"optimize": {"metric": "CD", "factor": [{"path": "a", "low": 0.0, "high": 1.0}]}})

    assert discrete.method == "grid_search"
    assert continuous.method == "coordinate_descent"


def test_optimize_section_rejects_a_method_its_factors_cannot_feed() -> None:
    with pytest.raises(PlanError):
        build_optimize({"optimize": {"metric": "CD", "method": "coordinate_descent", "factor": [{"path": "a", "values": [1, 2]}]}})
    with pytest.raises(PlanError):
        build_optimize({"optimize": {"metric": "CD", "method": "grid_search", "factor": [{"path": "a", "low": 0.0, "high": 1.0}]}})


def test_optimize_section_rejects_an_unknown_goal() -> None:
    with pytest.raises(PlanError):
        build_optimize({"optimize": {"metric": "CD", "goal": "sideways", "factor": [{"path": "a", "values": [1]}]}})


def test_optimize_section_requires_a_usable_factor() -> None:
    with pytest.raises(PlanError):
        build_optimize({"optimize": {"metric": "CD", "factor": [{"path": "a"}]}})
    with pytest.raises(PlanError):
        build_optimize({"optimize": {"metric": "CD", "factor": []}})


def test_grid_search_finds_the_lowest_drag_design(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    watcher = _parabola_project(tmp_path, _GRID)

    assert _optimize(watcher, tmp_path / "optimize.csv") == 0

    output = capsys.readouterr().out
    assert "best design: geometry.twist=3" in output
    assert "best CD = 0.01" in output


def test_coordinate_descent_converges_on_the_known_optimum(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The parabola's minimum is at 3.0; a search that stops elsewhere is wrong."""

    watcher = _parabola_project(tmp_path, _DESCENT)

    assert _optimize(watcher, tmp_path / "optimize.csv") == 0

    line = [row for row in capsys.readouterr().out.splitlines() if row.startswith("best design")][0]
    best = float(line.split("=")[1])
    assert best == pytest.approx(3.0, abs=0.1)


def test_optimize_maximizes_when_the_goal_says_so(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    watcher = _parabola_project(tmp_path, _GRID.replace('goal = "minimize"', 'goal = "maximize"'))

    _optimize(watcher, tmp_path / "optimize.csv")

    # The parabola is largest at the far end of the grid, 0.0 being 9 units away
    # from the minimum versus 4.5 being 1.5 away.
    assert "best design: geometry.twist=0" in capsys.readouterr().out


def test_every_evaluation_gets_its_own_directory(tmp_path: Path) -> None:
    watcher = _parabola_project(tmp_path, _GRID)

    _optimize(watcher, tmp_path / "optimize.csv")

    directories = sorted(path.name for path in tmp_path.glob("runs/optimize-*/case_*"))
    assert len(directories) == 4
    assert len(set(directories)) == 4


def test_optimize_records_every_evaluation_in_the_csv(tmp_path: Path) -> None:
    watcher = _parabola_project(tmp_path, _GRID)

    _optimize(watcher, tmp_path / "optimize.csv")

    rows = (tmp_path / "optimize.csv").read_text(encoding="utf-8").strip().splitlines()
    assert len(rows) == 5


def test_optimize_refuses_a_metric_that_is_not_declared(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    watcher = _project(
        tmp_path,
        """
[parameters.geometry]
twist = 0.0

[backends.solver]
command = ["echo", "solve"]

[workflow]
solve = "solver"
"""
        + _GRID,
    )

    assert _optimize(watcher, tmp_path / "optimize.csv") == 1
    assert "no [[metrics]] entry named 'CD'" in capsys.readouterr().out


def test_a_failing_design_is_infeasible_not_optimal(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A crashed run yields no metric, and must never be reported as the best."""

    watcher = _project(
        tmp_path,
        """
[parameters.geometry]
twist = 0.0

[backends.solver]
command = ["false"]

[workflow]
solve = "solver"

[[metrics]]
name = "CD"
source = "history.csv"
column = "CD"
"""
        + _GRID,
    )

    assert _optimize(watcher, tmp_path / "optimize.csv") == 1
    output = capsys.readouterr().out
    assert "treated as infeasible" in output
    assert "every design failed" in output
