"""Tests for the research layer: study, scheduler, results, optimize, convergence."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from cfdlab.orchestrator.backend import CommandBackend
from cfdlab.orchestrator.convergence import (
    ConvergenceError,
    grid_convergence,
    residual_converged,
)
from cfdlab.orchestrator.engine import Stage
from cfdlab.orchestrator.optimize import coordinate_descent, grid_search
from cfdlab.orchestrator.results import MetricSpec, ResultTable, extract_metrics
from cfdlab.orchestrator.scheduler import (
    LocalScheduler,
    SlurmOptions,
    SlurmScheduler,
    build_cases,
)
from cfdlab.orchestrator.study import (
    ContinuousFactor,
    DiscreteFactor,
    StudyError,
    apply_override,
    full_factorial,
    latin_hypercube,
    one_at_a_time,
    random_sample,
)


# --------------------------------------------------------------------------- #
# Feature 1 — parametric study / DOE
# --------------------------------------------------------------------------- #
def test_full_factorial_is_cartesian_product() -> None:
    factors = [DiscreteFactor("solve.mach", (0.2, 0.5)), DiscreteFactor("geometry.aoa", (0, 5, 10))]
    overrides = full_factorial(factors)
    assert len(overrides) == 6
    assert {"solve.mach": 0.2, "geometry.aoa": 0} in overrides
    assert {"solve.mach": 0.5, "geometry.aoa": 10} in overrides


def test_one_at_a_time_keeps_others_fixed() -> None:
    baseline = {"solve.mach": 0.3, "geometry.aoa": 0}
    factors = [DiscreteFactor("solve.mach", (0.3, 0.6)), DiscreteFactor("geometry.aoa", (0, 5))]
    overrides = one_at_a_time(baseline, factors)
    assert overrides[0] == baseline
    assert {"solve.mach": 0.6, "geometry.aoa": 0} in overrides
    assert {"solve.mach": 0.3, "geometry.aoa": 5} in overrides
    assert len(overrides) == 3


def test_latin_hypercube_projects_uniformly_and_is_seeded() -> None:
    factors = [ContinuousFactor("solve.mach", 0.0, 1.0)]
    samples = latin_hypercube(factors, 10, seed=1)
    values = sorted(override["solve.mach"] for override in samples)
    for index, value in enumerate(values):
        assert index / 10 <= value <= (index + 1) / 10
    assert latin_hypercube(factors, 10, seed=1) == samples


def test_random_sample_respects_bounds_and_seed() -> None:
    factors = [ContinuousFactor("geometry.aoa", 2.0, 8.0)]
    samples = random_sample(factors, 20, seed=7)
    assert all(2.0 <= override["geometry.aoa"] <= 8.0 for override in samples)
    assert random_sample(factors, 20, seed=7) == samples


def test_apply_override_writes_nested_paths_without_mutating_base() -> None:
    base = {"solve": {"mach": 0.3, "iterations": 500}}
    merged = apply_override(base, {"solve.mach": 0.6})
    assert merged["solve"]["mach"] == 0.6
    assert merged["solve"]["iterations"] == 500
    assert base["solve"]["mach"] == 0.3


def test_study_rejects_empty_factor_values() -> None:
    with pytest.raises(StudyError):
        DiscreteFactor("solve.mach", ())


# --------------------------------------------------------------------------- #
# Feature 2 — parallel / cluster scheduler
# --------------------------------------------------------------------------- #
def _echo_backends() -> dict[str, CommandBackend]:
    return {"solve": CommandBackend("solve", (sys.executable, "-c", "import os;print('mach', {solve.mach})".replace("{solve.mach}", "0")))}


def test_local_scheduler_runs_all_cases() -> None:
    backend = CommandBackend("solve", (sys.executable, "-c", "print('{solve.mach}')"))
    stages = {Stage.SOLVE: "solve"}
    overrides = full_factorial([DiscreteFactor("solve.mach", (0.2, 0.5, 0.8))])
    cases = build_cases({"solve": {"mach": 0.0}}, overrides)
    scheduler = LocalScheduler({"solve": backend}, stages, max_workers=3)
    results = scheduler.run(cases)
    assert len(results) == 3
    assert all(result.succeeded for result in results)
    assert [result.case.index for result in results] == [0, 1, 2]


def test_local_scheduler_reports_failure_without_crashing() -> None:
    backend = CommandBackend("solve", (sys.executable, "-c", "import sys;sys.exit(1)"))
    cases = build_cases({"solve": {"mach": 0.0}}, [{"solve.mach": 0.2}])
    scheduler = LocalScheduler({"solve": backend}, {Stage.SOLVE: "solve"})
    results = scheduler.run(cases)
    assert not results[0].succeeded


def test_case_label_encodes_overrides() -> None:
    cases = build_cases({"solve": {"mach": 0.0}}, [{"solve.mach": 0.5}])
    assert cases[0].label == "case_0000_solve_mach=0.5"


def test_slurm_scheduler_renders_script_with_stages(tmp_path: Path) -> None:
    backend = CommandBackend("solve", ("SU2_CFD", "{solve.config}"))
    stages = {Stage.SOLVE: "solve"}
    cases = build_cases({"solve": {"config": "case.cfg"}}, [{"solve.config": "a.cfg"}])
    scheduler = SlurmScheduler({"solve": backend}, stages, SlurmOptions(partition="compute", ntasks=8), submit=False)
    script = scheduler.render_script(cases[0])
    assert "#SBATCH --partition=compute" in script
    assert "#SBATCH --ntasks=8" in script
    assert "SU2_CFD a.cfg" in script


def test_slurm_scheduler_without_submit_returns_script_paths(tmp_path: Path) -> None:
    backend = CommandBackend("solve", ("SU2_CFD", "{solve.config}"))
    cases = build_cases({"solve": {"config": "case.cfg"}}, [{"solve.config": "a.cfg"}])
    scheduler = SlurmScheduler({"solve": backend}, {Stage.SOLVE: "solve"}, submit=False)
    mapping = scheduler.submit_all(cases, tmp_path)
    assert Path(mapping[0]).exists()


# --------------------------------------------------------------------------- #
# Feature 3 — structured results
# --------------------------------------------------------------------------- #
SOLVER_LOG = """
 Iteration    Res[Rho]      CL       CD
 1           -2.1          0.10     0.020
 2           -4.5          0.42     0.011
 3           -7.8          0.55     0.009
"""


def test_metric_spec_extracts_last_occurrence() -> None:
    residual = MetricSpec("residual", r"-(\d+\.\d+)", occurrence="last")
    assert residual.extract(SOLVER_LOG) == 7.8
    first = MetricSpec("residual", r"-(\d+\.\d+)", occurrence="first")
    assert first.extract(SOLVER_LOG) == 2.1
    assert extract_metrics(SOLVER_LOG, [residual])["residual"] == 7.8



def test_result_table_exports_csv_with_parameters_and_metrics() -> None:
    table = ResultTable()
    table.add_case("case_0", {"solve": {"mach": 0.3}}, SOLVER_LOG, [MetricSpec("residual", r"-(\d+\.\d+)")])
    csv_text = table.to_csv()
    assert "solve.mach" in csv_text
    assert "residual" in csv_text
    assert "0.3" in csv_text


def test_result_table_best_minimizes_metric() -> None:
    table = ResultTable()
    table.add(_row("a", 0.02))
    table.add(_row("b", 0.009))
    table.add(_row("c", 0.015))
    assert table.best("cd", minimize=True).label == "b"
    assert table.best("cd", minimize=False).label == "a"


def _row(label: str, cd: float):
    from cfdlab.orchestrator.results import ResultRow

    return ResultRow(label, {"solve": {"mach": 0.3}}, {"cd": cd})


# --------------------------------------------------------------------------- #
# Feature 4 — optimization
# --------------------------------------------------------------------------- #
def test_grid_search_finds_discrete_minimum() -> None:
    def objective(design: dict) -> float:
        return (design["x"] - 3) ** 2

    factors = [DiscreteFactor("x", (1, 2, 3, 4, 5))]
    result = grid_search(objective, factors)
    assert result.best_design == {"x": 3}
    assert result.best_cost == 0
    assert result.evaluations == 5


def test_coordinate_descent_minimizes_quadratic_bowl() -> None:
    def objective(design: dict) -> float:
        return (design["x"] - 0.7) ** 2 + (design["y"] + 0.2) ** 2

    factors = [ContinuousFactor("x", -1.0, 1.0), ContinuousFactor("y", -1.0, 1.0)]
    result = coordinate_descent(objective, factors, min_step=1e-3, max_iterations=500)
    assert result.best_cost < 1e-2
    assert abs(result.best_design["x"] - 0.7) < 0.15


def test_grid_search_can_maximize() -> None:
    def objective(design: dict) -> float:
        return -(design["x"] - 2) ** 2

    result = grid_search(objective, [DiscreteFactor("x", (0, 1, 2, 3))], maximize=True)
    assert result.best_design == {"x": 2}


# --------------------------------------------------------------------------- #
# Feature 5 — convergence
# --------------------------------------------------------------------------- #
def test_residual_converged_below_tolerance() -> None:
    report = residual_converged([1e-2, 1e-4, 1e-7], tolerance=1e-6)
    assert report.converged
    assert report.final_residual == 1e-7


def test_residual_plateau_reported_as_not_converged() -> None:
    report = residual_converged([1e-2, 1e-3, 1e-3, 1e-3, 1e-3, 1e-3], tolerance=1e-6)
    assert not report.converged
    assert "plateau" in report.reason


def test_grid_convergence_recovers_second_order() -> None:
    # Construct values with known order p=2, r=2, exact=1.0.
    exact = 1.0
    r = 2.0
    fine = exact + 0.01
    medium = exact + 0.01 * r**2
    coarse = exact + 0.01 * r**4
    report = grid_convergence(fine, medium, coarse, r)
    assert abs(report.observed_order - 2.0) < 1e-6
    assert abs(report.extrapolated_value - exact) < 1e-6
    assert report.gci_fine > 0


def test_grid_convergence_rejects_non_monotonic() -> None:
    with pytest.raises(ConvergenceError):
        grid_convergence(1.0, 1.5, 1.2, 2.0)
