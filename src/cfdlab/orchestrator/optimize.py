"""Closed-loop optimization over the orchestrator.

An *objective* runs one case for a candidate design (a mapping of dotted
parameter paths to values), extracts a scalar metric from the solver output, and
returns it. The optimizers here drive that objective toward a minimum:

* :func:`grid_search` evaluates a discrete design space exhaustively.
* :func:`coordinate_descent` improves one parameter at a time with a shrinking
  step, a robust derivative-free method for a handful of continuous variables.

Both are derivative-free and treat the objective as a black box, which is what
running an external CAE pipeline requires. This module performs no simulation
itself; it only decides which design to try next.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

from .study import ContinuousFactor, DiscreteFactor, Override, full_factorial

# An objective maps a design (parameter overrides) to a scalar cost to minimize.
Objective = Callable[[Override], float]


class OptimizeError(ValueError):
    """Raised when an optimization cannot be set up or run."""


@dataclass(frozen=True, slots=True)
class Evaluation:
    """One design that was tried and its resulting cost."""

    design: Override
    cost: float


@dataclass(slots=True)
class OptimizationResult:
    """The best design found plus the full history of evaluations."""

    best_design: Override
    best_cost: float
    history: list[Evaluation] = field(default_factory=list)

    @property
    def evaluations(self) -> int:
        return len(self.history)


def _maximizing(objective: Objective, maximize: bool) -> Objective:
    if not maximize:
        return objective
    return lambda design: -objective(design)


def grid_search(objective: Objective, factors: Sequence[DiscreteFactor], maximize: bool = False) -> OptimizationResult:
    """Evaluate every combination of discrete factors and keep the best."""

    if not factors:
        raise OptimizeError("Grid search needs at least one factor.")
    cost_of = _maximizing(objective, maximize)
    history: list[Evaluation] = []
    best_design: Override | None = None
    best_internal = float("inf")
    for design in full_factorial(factors):
        cost = cost_of(design)
        history.append(Evaluation(design, cost if not maximize else -cost))
        # The first design must be accepted even when its cost is infinite, or a
        # grid on which every design fails would leave nothing to report at all.
        if best_design is None or cost < best_internal:
            best_internal = cost
            best_design = design
    if best_design is None:
        raise OptimizeError("Grid search produced no designs to evaluate.")

    return OptimizationResult(best_design, best_internal if not maximize else -best_internal, history)


def coordinate_descent(
    objective: Objective,
    factors: Sequence[ContinuousFactor],
    start: Mapping[str, float] | None = None,
    initial_step: float = 0.25,
    step_shrink: float = 0.5,
    min_step: float = 1e-3,
    max_iterations: int = 100,
    maximize: bool = False,
) -> OptimizationResult:
    """Derivative-free coordinate descent on normalized [0, 1] design axes.

    Each factor is searched in its own normalized coordinate; a step is taken up
    or down whenever it lowers the cost, and the step size shrinks once no axis
    can improve. Bounds come from the factors, so every trial design is feasible.
    """

    if not factors:
        raise OptimizeError("Coordinate descent needs at least one factor.")
    if not 0.0 < step_shrink < 1.0:
        raise OptimizeError("step_shrink must be between 0 and 1.")
    cost_of = _maximizing(objective, maximize)

    units: dict[str, float] = {}
    for factor in factors:
        if start is not None and factor.path in start:
            span = factor.high - factor.low
            units[factor.path] = 0.5 if span == 0 else min(1.0, max(0.0, (start[factor.path] - factor.low) / span))
        else:
            units[factor.path] = 0.5

    def design_from(unit_map: Mapping[str, float]) -> Override:
        return {factor.path: factor.at(unit_map[factor.path]) for factor in factors}

    history: list[Evaluation] = []

    def evaluate(unit_map: Mapping[str, float]) -> float:
        design = design_from(unit_map)
        cost = cost_of(design)
        history.append(Evaluation(design, cost if not maximize else -cost))
        return cost

    best_cost = evaluate(units)
    step = initial_step
    iterations = 0
    while step >= min_step and iterations < max_iterations:
        improved = False
        for factor in factors:
            for direction in (+1.0, -1.0):
                iterations += 1
                if iterations > max_iterations:
                    break
                trial = dict(units)
                trial[factor.path] = min(1.0, max(0.0, units[factor.path] + direction * step))
                if trial[factor.path] == units[factor.path]:
                    continue
                cost = evaluate(trial)
                if cost < best_cost:
                    best_cost = cost
                    units = trial
                    improved = True
        if not improved:
            step *= step_shrink
    best_design = design_from(units)
    return OptimizationResult(best_design, best_cost if not maximize else -best_cost, history)
