"""
Cylinder primitive.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..primitive import Primitive


@dataclass(slots=True)
class Cylinder(Primitive):

    radius: float

    height: float

    origin: tuple[float, float, float] = (
        0.0,
        0.0,
        0.0,
    )

    axis: tuple[float, float, float] = (
        0.0,
        0.0,
        1.0,
    )

    @property
    def primitive_type(self) -> str:

        return "cylinder"

    @property
    def dimension(self) -> int:

        return 3