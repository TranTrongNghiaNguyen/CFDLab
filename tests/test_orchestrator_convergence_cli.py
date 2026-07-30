from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.orchestrator.cli import _converge
from cfdlab.orchestrator.config import load_project_config
from cfdlab.orchestrator.convergence import ConvergenceError, grid_convergence
from cfdlab.orchestrator.plan import PlanError, build_refinement
from cfdlab.orchestrator.watch import ProjectWatcher


# A stand-in solver whose answer converges as h^2 toward 1.0, which is what a
# second-order scheme does. The observed order must come back as 2.
_SECOND_ORDER_SOLVER = """import sys
h = float(sys.argv[1])
open("history.csv", "w").write("CL\\n%.12f\\n" % (1.0 + h * h))
"""


def _project(tmp_path: Path, body: str) -> ProjectWatcher:
    project = tmp_path / "project.toml"
    project.write_text(body, encoding="utf-8")
    return ProjectWatcher(load_project_config(project))


def _second_order_project(tmp_path: Path) -> ProjectWatcher:
    (tmp_path / "solver.py").write_text(_SECOND_ORDER_SOLVER, encoding="utf-8")
    return _project(
        tmp_path,
        """
[parameters.mesh]
size = 0.4

[backends.solver]
command = ["python3", "solver.py", "{mesh.size}"]

[workflow]
solve = "solver"

[[metrics]]
name = "CL"
source = "history.csv"
column = "CL"

[refinement]
path = "mesh.size"
sizes = [0.4, 0.2, 0.1]
metric = "CL"
""",
    )


def test_refinement_section_is_parsed_coarse_to_fine() -> None:
    plan = build_refinement({"refinement": {"path": "mesh.size", "sizes": [0.4, 0.2, 0.1], "metric": "CL"}})

    assert plan.sizes == (0.4, 0.2, 0.1)
    assert plan.ratio == pytest.approx(2.0)
    assert plan.overrides() == [{"mesh.size": 0.4}, {"mesh.size": 0.2}, {"mesh.size": 0.1}]


def test_refinement_requires_three_decreasing_sizes() -> None:
    with pytest.raises(PlanError):
        build_refinement({"refinement": {"path": "mesh.size", "sizes": [0.4, 0.2], "metric": "CL"}})
    with pytest.raises(PlanError):
        build_refinement({"refinement": {"path": "mesh.size", "sizes": [0.1, 0.2, 0.4], "metric": "CL"}})


def test_refinement_requires_a_constant_ratio() -> None:
    """An uneven triple makes the observed order meaningless, not merely rough."""

    with pytest.raises(PlanError):
        build_refinement({"refinement": {"path": "mesh.size", "sizes": [0.4, 0.2, 0.15], "metric": "CL"}})


def test_missing_refinement_section_is_reported() -> None:
    with pytest.raises(PlanError):
        build_refinement({})


def test_converge_recovers_the_second_order_rate_of_a_known_solver(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    watcher = _second_order_project(tmp_path)

    assert _converge(watcher, tmp_path / "convergence.csv") == 0

    output = capsys.readouterr().out
    assert "observed order p = 2.000" in output
    assert "extrapolated CL (zero grid spacing) = 1" in output


def test_converge_runs_each_grid_in_its_own_directory(tmp_path: Path) -> None:
    watcher = _second_order_project(tmp_path)

    _converge(watcher, tmp_path / "convergence.csv")

    histories = sorted(tmp_path.glob("runs/converge-*/case_*/history.csv"))
    assert len(histories) == 3
    assert len({path.read_text(encoding="utf-8") for path in histories}) == 3


def test_converge_writes_one_csv_row_per_grid(tmp_path: Path) -> None:
    watcher = _second_order_project(tmp_path)

    _converge(watcher, tmp_path / "convergence.csv")

    rows = (tmp_path / "convergence.csv").read_text(encoding="utf-8").strip().splitlines()
    assert len(rows) == 4


def test_converge_refuses_a_metric_that_is_not_declared(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    watcher = _project(
        tmp_path,
        """
[parameters.mesh]
size = 0.4

[backends.solver]
command = ["echo", "solve"]

[workflow]
solve = "solver"

[refinement]
path = "mesh.size"
sizes = [0.4, 0.2, 0.1]
metric = "CL"
""",
    )

    assert _converge(watcher, tmp_path / "convergence.csv") == 1
    assert "no [[metrics]] entry named 'CL'" in capsys.readouterr().out


def test_converge_reports_a_failed_grid_instead_of_a_bogus_order(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A missing number must not be extrapolated into a confident-looking result."""

    watcher = _project(
        tmp_path,
        """
[parameters.mesh]
size = 0.4

[backends.solver]
command = ["false"]

[workflow]
solve = "solver"

[[metrics]]
name = "CL"
source = "history.csv"
column = "CL"

[refinement]
path = "mesh.size"
sizes = [0.4, 0.2, 0.1]
metric = "CL"
""",
    )

    assert _converge(watcher, tmp_path / "convergence.csv") == 1
    assert "cannot assess grid convergence" in capsys.readouterr().out


def test_the_real_su2_naca0012_triple_is_refused_as_non_monotonic() -> None:
    """These are the CL values Gmsh + SU2 actually produced on three grids.

    Coarse 0.21669, medium 0.20774, fine 0.24161 do not approach a limit from
    one side, so no order of accuracy exists. Reporting a number here would be
    the worst possible outcome: a made-up p that looks like verification. The
    physical reading is that 250 iterations on an inviscid triangular mesh with
    no boundary-layer resolution is not yet in the asymptotic range.
    """

    with pytest.raises(ConvergenceError, match="Non-monotonic"):
        grid_convergence(0.2416131628, 0.2077410459, 0.2166899102, 2.0)

