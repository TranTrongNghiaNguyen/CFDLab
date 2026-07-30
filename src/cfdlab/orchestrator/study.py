"""Parametric studies (DOE): turn parameter sweeps into concrete case overrides.

A *study* describes how one or more parameters should vary. Sampling it produces
a list of *overrides* — each override is a mapping of dotted parameter paths to
values, e.g. ``{"solve.mach": 0.3, "geometry.aoa": 2.0}``. The scheduler applies
each override on top of the base project parameters and runs one case per set.

This module owns no engineering software and performs no simulation. It only
generates the parameter combinations that the rest of the orchestrator will run.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import product
import random
from typing import Any


class StudyError(ValueError):
    """Raised when a study cannot be built or sampled."""


Override = dict[str, Any]


@dataclass(frozen=True, slots=True)
class DiscreteFactor:
    """A parameter that takes one of an explicit list of values."""

    path: str
    values: tuple[Any, ...]

    def __post_init__(self) -> None:
        if not self.path:
            raise StudyError("A factor needs a non-empty parameter path.")
        if not self.values:
            raise StudyError(f"Discrete factor '{self.path}' needs at least one value.")


@dataclass(frozen=True, slots=True)
class ContinuousFactor:
    """A parameter that varies continuously between two bounds."""

    path: str
    low: float
    high: float

    def __post_init__(self) -> None:
        if not self.path:
            raise StudyError("A factor needs a non-empty parameter path.")
        if self.high < self.low:
            raise StudyError(f"Continuous factor '{self.path}' has high < low.")

    def at(self, unit: float) -> float:
        """Map a value in [0, 1] onto [low, high]."""

        return self.low + (self.high - self.low) * unit


def full_factorial(factors: Sequence[DiscreteFactor]) -> list[Override]:
    """Every combination of every discrete factor (Cartesian product)."""

    if not factors:
        raise StudyError("Full factorial needs at least one factor.")
    combos = product(*(factor.values for factor in factors))
    return [{factor.path: value for factor, value in zip(factors, combo)} for combo in combos]


def one_at_a_time(baseline: Override, factors: Sequence[DiscreteFactor]) -> list[Override]:
    """Vary a single factor at a time around a baseline, keeping others fixed.

    The baseline case is emitted first, then each off-baseline value of each
    factor. This is the classic OAT screening design.
    """

    if not factors:
        raise StudyError("One-at-a-time needs at least one factor.")
    overrides: list[Override] = [dict(baseline)]
    for factor in factors:
        for value in factor.values:
            if baseline.get(factor.path) == value:
                continue
            case = dict(baseline)
            case[factor.path] = value
            overrides.append(case)
    return overrides


def random_sample(factors: Sequence[ContinuousFactor], samples: int, seed: int | None = None) -> list[Override]:
    """Independent uniform random samples inside the factor bounds."""

    if not factors:
        raise StudyError("Random sampling needs at least one factor.")
    if samples < 1:
        raise StudyError("Random sampling needs at least one sample.")
    rng = random.Random(seed)
    return [{factor.path: factor.at(rng.random()) for factor in factors} for _ in range(samples)]


def latin_hypercube(factors: Sequence[ContinuousFactor], samples: int, seed: int | None = None) -> list[Override]:
    """Latin-hypercube sampling: one stratified sample per interval per factor.

    Each factor's range is split into ``samples`` equal intervals; every interval
    contributes exactly one sample, and the per-factor draws are shuffled
    independently so the projection onto each axis stays uniform.
    """

    if not factors:
        raise StudyError("Latin-hypercube sampling needs at least one factor.")
    if samples < 1:
        raise StudyError("Latin-hypercube sampling needs at least one sample.")
    rng = random.Random(seed)
    columns: dict[str, list[float]] = {}
    for factor in factors:
        units = [(index + rng.random()) / samples for index in range(samples)]
        rng.shuffle(units)
        columns[factor.path] = [factor.at(unit) for unit in units]
    return [{factor.path: columns[factor.path][row] for factor in factors} for row in range(samples)]


def _set_path(parameters: dict[str, Any], path: str, value: Any) -> None:
    parts = path.split(".")
    target = parameters
    for part in parts[:-1]:
        nxt = target.get(part)
        if not isinstance(nxt, dict):
            nxt = {}
            target[part] = nxt
        target = nxt
    target[parts[-1]] = value


def apply_override(base: dict[str, Any], override: Override) -> dict[str, Any]:
    """Return a deep-ish copy of ``base`` with ``override`` paths written in."""

    merged = _deep_copy(base)
    for path, value in override.items():
        _set_path(merged, path, value)
    return merged


def _deep_copy(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _deep_copy(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_deep_copy(item) for item in value]
    return value
