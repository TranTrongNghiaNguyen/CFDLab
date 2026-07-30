"""Aerodynamic research helpers built on orchestration primitives.

These helpers generate case parameters and metric extractors. They do not compute
aerodynamics; external solvers produce the data that these extractors read.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from .results import MetricSpec
from .study import Override


@dataclass(frozen=True, slots=True)
class AerodynamicSweep:
    """Generate standard AoA/Mach/Reynolds polar overrides."""

    angles: tuple[float, ...]
    mach: tuple[float, ...]
    reynolds: tuple[float, ...]
    angle_path: str = "geometry.aoa"
    mach_path: str = "solve.mach"
    reynolds_path: str = "physics.reynolds"

    def overrides(self) -> list[Override]:
        return [
            {self.angle_path: angle, self.mach_path: mach, self.reynolds_path: reynolds}
            for angle, mach, reynolds in product(self.angles, self.mach, self.reynolds)
        ]


def polar_metrics() -> list[MetricSpec]:
    """Common CL/CD/CM/residual regex metrics for solver logs or post output."""

    number = r"([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)"
    return [
        MetricSpec("CL", rf"\bCL\s*[=:]\s*{number}"),
        MetricSpec("CD", rf"\bCD\s*[=:]\s*{number}"),
        MetricSpec("CM", rf"\bCM\s*[=:]\s*{number}"),
        MetricSpec("residual", rf"\bResidual\s*[=:]\s*{number}"),
    ]
