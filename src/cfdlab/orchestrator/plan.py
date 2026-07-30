"""Load study, metric, and scheduler settings from a project document.

These optional TOML sections turn a single-case project into a research batch:

    [study]
    design = "full_factorial"   # or one_at_a_time | random | latin_hypercube
    samples = 20                 # for random / latin_hypercube
    seed = 1

    [[study.factor]]
    path = "solve.mach"
    values = [0.2, 0.5, 0.8]     # discrete factor

    [[study.factor]]
    path = "geometry.aoa"
    low = 0.0                    # continuous factor
    high = 10.0

    [[metrics]]
    name = "CL"
    pattern = "CL:\\s*([-0-9.]+)"
    occurrence = "last"

    [scheduler]
    workers = 4

This module only reads configuration; it launches nothing.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .loops import CouplingLoop, LoopCondition, LoopError
from .results import MetricSpec, ResultError, metrics_from_document

from .study import (
    ContinuousFactor,
    DiscreteFactor,
    Override,
    StudyError,
    full_factorial,
    latin_hypercube,
    one_at_a_time,
    random_sample,
)


class PlanError(ValueError):
    """Raised when the study/metrics/scheduler sections are malformed."""


def _discrete_factors(entries: Sequence[Mapping[str, Any]]) -> list[DiscreteFactor]:
    factors: list[DiscreteFactor] = []
    for entry in entries:
        if "values" in entry:
            factors.append(DiscreteFactor(str(entry["path"]), tuple(entry["values"])))
    return factors


def _continuous_factors(entries: Sequence[Mapping[str, Any]]) -> list[ContinuousFactor]:
    factors: list[ContinuousFactor] = []
    for entry in entries:
        if "low" in entry and "high" in entry:
            factors.append(ContinuousFactor(str(entry["path"]), float(entry["low"]), float(entry["high"])))
    return factors


def build_overrides(document: Mapping[str, Any]) -> list[Override]:
    """Turn the ``[study]`` section into a concrete list of parameter overrides."""

    study = document.get("study")
    if not isinstance(study, Mapping):
        raise PlanError("No [study] section found; add one to run a sweep.")
    entries = study.get("factor", [])
    if not isinstance(entries, list) or not entries:
        raise PlanError("A [study] needs at least one [[study.factor]].")
    if not all(isinstance(entry, Mapping) and "path" in entry for entry in entries):
        raise PlanError("Each [[study.factor]] needs a 'path'.")
    design = str(study.get("design", "full_factorial"))
    seed = study.get("seed")
    seed = int(seed) if seed is not None else None
    try:
        if design == "full_factorial":
            return full_factorial(_discrete_factors(entries))
        if design == "one_at_a_time":
            baseline = {str(entry["path"]): entry["values"][0] for entry in entries if "values" in entry}
            return one_at_a_time(baseline, _discrete_factors(entries))
        samples = study.get("samples")
        if samples is None:
            raise PlanError(f"Design '{design}' needs 'samples'.")
        if design == "random":
            return random_sample(_continuous_factors(entries), int(samples), seed)
        if design == "latin_hypercube":
            return latin_hypercube(_continuous_factors(entries), int(samples), seed)
    except StudyError as error:
        raise PlanError(str(error)) from error
    raise PlanError(f"Unknown study design '{design}'.")


def build_metrics(document: Mapping[str, Any]) -> list[MetricSpec]:
    """Turn the ``[[metrics]]`` array into metric specs (empty if absent)."""

    entries = document.get("metrics", [])
    if not entries:
        return []
    if not isinstance(entries, list) or not all(isinstance(entry, Mapping) for entry in entries):
        raise PlanError("[[metrics]] must be an array of tables.")
    return metrics_from_document(entries)


def build_loops(document: Mapping[str, Any]) -> list[CouplingLoop]:
    """Turn the ``[[loops]]`` array into loop definitions (empty if absent).

        [[loops]]
        id = "fsi"
        nodes = ["fluid", "transfer", "solid"]
        max_iterations = 50
        counter = "solve.coupling_step"   # optional

        [loops.until]                     # omit for a fixed march
        name = "interface_residual"
        source = "coupling/residual.csv"
        column = "residual"
        below = 1e-4

    The ``until`` table is a metric definition plus a threshold. The number it
    names is written by the coupling tool, not by CFDLab; omitting ``until``
    makes the loop run ``max_iterations`` times, which is what transient
    marching needs.
    """

    entries = document.get("loops", [])
    if not entries:
        return []
    if not isinstance(entries, list) or not all(isinstance(entry, Mapping) for entry in entries):
        raise PlanError("[[loops]] must be an array of tables.")
    loops: list[CouplingLoop] = []
    for entry in entries:
        nodes = entry.get("nodes", [])
        if not isinstance(nodes, list) or not all(isinstance(node, str) for node in nodes):
            raise PlanError("A [[loops]] entry needs 'nodes' as an array of node ids.")
        max_iterations = entry.get("max_iterations")
        if not isinstance(max_iterations, int) or isinstance(max_iterations, bool):
            raise PlanError(f"Loop '{entry.get('id', '?')}' needs an integer 'max_iterations'.")
        counter = entry.get("counter")
        if counter is not None and not isinstance(counter, str):
            raise PlanError(f"Loop '{entry.get('id', '?')}' 'counter' must be a parameter path.")
        try:
            loops.append(
                CouplingLoop(
                    id=str(entry.get("id", "")),
                    nodes=tuple(nodes),
                    max_iterations=max_iterations,
                    until=_loop_condition(entry.get("until")),
                    counter=counter,
                    description=str(entry.get("description", "")),
                )
            )
        except (LoopError, ResultError) as error:
            raise PlanError(str(error)) from error
    if len({loop.id for loop in loops}) != len(loops):
        raise PlanError("[[loops]] ids must be unique.")
    return loops


def _loop_condition(entry: Any) -> LoopCondition | None:
    """Read one ``[loops.until]`` table into a stop condition."""

    if entry is None:
        return None
    if not isinstance(entry, Mapping):
        raise PlanError("[loops.until] must be a table.")
    below = entry.get("below")
    above = entry.get("above")
    for label, bound in (("below", below), ("above", above)):
        if bound is not None and (isinstance(bound, bool) or not isinstance(bound, (int, float))):
            raise PlanError(f"[loops.until] '{label}' must be a number.")
    metric = metrics_from_document([{key: value for key, value in entry.items() if key not in {"below", "above"}}])[0]
    return LoopCondition(metric, None if below is None else float(below), None if above is None else float(above))


def scheduler_workers(document: Mapping[str, Any]) -> int:
    """Read ``[scheduler] workers`` (defaults to 4)."""

    scheduler = document.get("scheduler", {})
    if not isinstance(scheduler, Mapping):
        raise PlanError("[scheduler] must be a table.")
    workers = scheduler.get("workers", 4)
    if not isinstance(workers, int) or workers < 1:
        raise PlanError("[scheduler] workers must be a positive integer.")
    return workers


@dataclass(frozen=True, slots=True)
class RefinementPlan:
    """A mesh-refinement study for a grid convergence (GCI) analysis.

    ``path`` is the mesh-sizing parameter to shrink, ``sizes`` are the coarse to
    fine values, and ``metric`` names the quantity whose grid convergence is
    assessed. ``ratio`` is the refinement factor between grids, which for a
    sizing length is the size ratio itself.
    """

    path: str
    sizes: tuple[float, ...]
    metric: str
    safety_factor: float = 1.25

    @property
    def ratio(self) -> float:
        """Refinement ratio between successive grids, coarse to fine."""

        return self.sizes[0] / self.sizes[1]

    def overrides(self) -> list[Override]:
        """One override per grid, ordered coarse to fine."""

        return [{self.path: size} for size in self.sizes]


def build_refinement(document: Mapping[str, Any]) -> RefinementPlan:
    """Read the ``[refinement]`` section that drives a ``converge`` run."""

    section = document.get("refinement")
    if not isinstance(section, Mapping):
        raise PlanError("No [refinement] section found; add one to run a grid convergence study.")
    path = section.get("path")
    if not isinstance(path, str) or not path:
        raise PlanError("[refinement] needs a string 'path' naming the mesh-sizing parameter.")
    metric = section.get("metric")
    if not isinstance(metric, str) or not metric:
        raise PlanError("[refinement] needs a string 'metric' naming the quantity to assess.")
    raw = section.get("sizes")
    if not isinstance(raw, list) or len(raw) != 3:
        raise PlanError("[refinement] 'sizes' must be three mesh sizes, coarse to fine.")
    try:
        sizes = tuple(float(value) for value in raw)
    except (TypeError, ValueError) as error:
        raise PlanError("[refinement] 'sizes' must be numbers.") from error
    if not sizes[0] > sizes[1] > sizes[2]:
        raise PlanError("[refinement] 'sizes' must decrease, coarse to fine.")
    # A constant ratio is what Roache's GCI assumes; an uneven triple would give
    # an observed order that silently means nothing.
    if abs((sizes[0] / sizes[1]) - (sizes[1] / sizes[2])) > 1e-6:
        raise PlanError("[refinement] 'sizes' must use a constant refinement ratio.")
    safety = section.get("safety_factor", 1.25)
    if not isinstance(safety, (int, float)) or safety <= 0:
        raise PlanError("[refinement] 'safety_factor' must be a positive number.")
    return RefinementPlan(path, sizes, metric, float(safety))


@dataclass(frozen=True, slots=True)
class OptimizePlan:
    """A closed-loop design optimization driven by the plugged-in programs."""

    metric: str
    maximize: bool
    method: str
    discrete: tuple[DiscreteFactor, ...]
    continuous: tuple[ContinuousFactor, ...]
    max_evaluations: int
    initial_step: float
    min_step: float


def build_optimize(document: Mapping[str, Any]) -> OptimizePlan:
    """Read the ``[optimize]`` section that drives an ``optimize`` run.

    ``method`` defaults to the one that fits the declared factors: an exhaustive
    grid over discrete values, coordinate descent over continuous bounds.
    """

    section = document.get("optimize")
    if not isinstance(section, Mapping):
        raise PlanError("No [optimize] section found; add one to run an optimization.")
    metric = section.get("metric")
    if not isinstance(metric, str) or not metric:
        raise PlanError("[optimize] needs a string 'metric' naming the objective.")
    goal = str(section.get("goal", "minimize"))
    if goal not in {"minimize", "maximize"}:
        raise PlanError("[optimize] 'goal' must be 'minimize' or 'maximize'.")
    entries = section.get("factor", [])
    if not isinstance(entries, list) or not entries:
        raise PlanError("An [optimize] needs at least one [[optimize.factor]].")
    if not all(isinstance(entry, Mapping) and isinstance(entry.get("path"), str) for entry in entries):
        raise PlanError("Each [[optimize.factor]] needs a string 'path'.")
    discrete = tuple(_discrete_factors(entries))
    continuous = tuple(_continuous_factors(entries))
    if not discrete and not continuous:
        raise PlanError("Each [[optimize.factor]] needs either 'values' or both 'low' and 'high'.")
    method = str(section.get("method", "grid_search" if discrete else "coordinate_descent"))
    if method not in {"grid_search", "coordinate_descent"}:
        raise PlanError("[optimize] 'method' must be 'grid_search' or 'coordinate_descent'.")
    if method == "grid_search" and not discrete:
        raise PlanError("[optimize] method 'grid_search' needs factors with 'values'.")
    if method == "coordinate_descent" and not continuous:
        raise PlanError("[optimize] method 'coordinate_descent' needs factors with 'low' and 'high'.")
    evaluations = section.get("max_evaluations", 40)
    if not isinstance(evaluations, int) or evaluations < 1:
        raise PlanError("[optimize] 'max_evaluations' must be a positive integer.")
    initial_step = section.get("initial_step", 0.25)
    min_step = section.get("min_step", 0.01)
    for name, value in (("initial_step", initial_step), ("min_step", min_step)):
        if not isinstance(value, (int, float)) or not 0.0 < value <= 1.0:
            raise PlanError(f"[optimize] '{name}' must be between 0 and 1.")
    return OptimizePlan(metric, goal == "maximize", method, discrete, continuous, evaluations, float(initial_step), float(min_step))

