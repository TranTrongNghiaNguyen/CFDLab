"""Iterative loops over a group of nodes: two-way coupling and transient marching.

A dependency graph runs once, top to bottom. That is enough for a one-way chain
(CAD to mesh to solve), but not for the two problems that dominate serious CAE
work:

* **Two-way coupling (FSI, CHT).** The fluid moves the structure, the structure
  changes the fluid boundary, and the pair must be re-solved until the interface
  stops changing. The same nodes run many times.
* **Transient marching.** A thousand time steps is the same node group executed a
  thousand times, each step advancing a counter the solver reads.

The loop is *orchestration*, not physics. CFDLab does not interpolate between
meshes, does not compute an interface residual, and does not decide what
convergence means numerically. A coupling tool (preCICE, ANSYS System Coupling,
MpCCI) does the data transfer and writes its residual to a file; this module
reads that number, compares it with the threshold the project declared, and
decides only one thing: *run the group again, or stop*.

Note that a loop needs no cycle in the graph. The nodes inside it still form a
normal acyclic chain (fluid, transfer, solid, transfer back); what repeats is the
whole chain. A genuine cycle in ``depends_on`` remains an error, because it is
almost always a typo rather than an intent to iterate.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from .results import MetricSpec


class LoopError(ValueError):
    """Raised when a loop is configured in a way that cannot be run."""


@dataclass(frozen=True, slots=True)
class LoopCondition:
    """When to stop, judged from a number an external program wrote.

    ``metric`` locates the value (a regex over a log, or a column of a CSV the
    coupling tool wrote). ``below``/``above`` is the threshold it must reach.
    CFDLab never produces this number; it only reads and compares it.
    """

    metric: MetricSpec
    below: float | None = None
    above: float | None = None

    def __post_init__(self) -> None:
        if self.below is None and self.above is None:
            raise LoopError(f"Loop condition on '{self.metric.name}' needs 'below' or 'above'.")
        if self.below is not None and self.above is not None:
            raise LoopError(f"Loop condition on '{self.metric.name}' cannot set both 'below' and 'above'.")

    def satisfied(self, value: float) -> bool:
        if self.below is not None:
            return value <= self.below
        return value >= self.above  # type: ignore[operator]

    def describe(self) -> str:
        if self.below is not None:
            return f"{self.metric.name} <= {self.below:g}"
        return f"{self.metric.name} >= {self.above:g}"  # type: ignore[str-format]


@dataclass(frozen=True, slots=True)
class CouplingLoop:
    """A group of nodes run repeatedly until a declared condition is met.

    With ``until`` set, the loop is a convergence loop: it stops as soon as the
    condition holds, and ``max_iterations`` is the safety cap that keeps a
    diverging case from running forever. With ``until`` absent, the loop is a
    fixed march: it runs exactly ``max_iterations`` times, which is what a
    transient run of N time steps needs.
    """

    id: str
    nodes: tuple[str, ...]
    max_iterations: int
    until: LoopCondition | None = None
    counter: str | None = None
    description: str = ""

    def __post_init__(self) -> None:
        if not self.id:
            raise LoopError("A loop needs a non-empty id.")
        if not self.nodes:
            raise LoopError(f"Loop '{self.id}' must name at least one node.")
        if len(set(self.nodes)) != len(self.nodes):
            raise LoopError(f"Loop '{self.id}' lists a node more than once.")
        if self.max_iterations < 1:
            raise LoopError(f"Loop '{self.id}' needs max_iterations >= 1.")

    @property
    def marches(self) -> bool:
        """True when the loop runs a fixed number of steps rather than converging."""

        return self.until is None


@dataclass(frozen=True, slots=True)
class LoopIteration:
    """What one pass over the node group did."""

    index: int
    succeeded: bool
    value: float | None = None


@dataclass(frozen=True, slots=True)
class LoopReport:
    """The outcome of a loop, with the history needed to judge it."""

    loop_id: str
    converged: bool
    reason: str
    iterations: tuple[LoopIteration, ...] = field(default_factory=tuple)

    @property
    def performed(self) -> int:
        return len(self.iterations)

    @property
    def values(self) -> tuple[float | None, ...]:
        return tuple(iteration.value for iteration in self.iterations)


def run_loop(
    loop: CouplingLoop,
    run_iteration: Callable[[int], bool],
    read_value: Callable[[int], float | None] | None = None,
) -> LoopReport:
    """Run ``loop`` by calling out for each iteration, and decide when to stop.

    ``run_iteration(index)`` launches the external programs for one pass and
    reports whether they succeeded. ``read_value(index)`` returns the number the
    coupling tool wrote for that pass. Both are injected, so this function stays
    free of any knowledge about how a program is launched or how a file is
    parsed.

    Four outcomes, each reported explicitly rather than inferred by the caller:

    * an iteration failed: stop now, because iterating on a failed solve is
      meaningless;
    * the condition cannot be evaluated: stop now, since a threshold that never
      sees a number would silently burn every remaining iteration;
    * the condition held: converged;
    * the cap was reached first: not converged, and the caller is told so
      instead of receiving a result that looks finished.
    """

    iterations: list[LoopIteration] = []
    for index in range(1, loop.max_iterations + 1):
        succeeded = run_iteration(index)
        if not succeeded:
            iterations.append(LoopIteration(index, False))
            return LoopReport(loop.id, False, f"iteration {index} failed; stopping", tuple(iterations))
        if loop.marches:
            iterations.append(LoopIteration(index, True))
            continue
        value = None if read_value is None else read_value(index)
        iterations.append(LoopIteration(index, True, value))
        if value is None:
            condition = loop.until.metric.name  # type: ignore[union-attr]
            return LoopReport(loop.id, False, f"cannot read '{condition}' after iteration {index}; stopping", tuple(iterations))
        if loop.until.satisfied(value):  # type: ignore[union-attr]
            return LoopReport(loop.id, True, f"{loop.until.describe()} reached at iteration {index}", tuple(iterations))  # type: ignore[union-attr]
    if loop.marches:
        return LoopReport(loop.id, True, f"completed {loop.max_iterations} iteration(s)", tuple(iterations))
    return LoopReport(loop.id, False, f"reached max_iterations={loop.max_iterations} without {loop.until.describe()}", tuple(iterations))  # type: ignore[union-attr]


def find_loop(loops: Sequence[CouplingLoop], loop_id: str) -> CouplingLoop:
    for loop in loops:
        if loop.id == loop_id:
            return loop
    known = ", ".join(loop.id for loop in loops) or "none configured"
    raise LoopError(f"Unknown loop '{loop_id}'. Available: {known}.")
