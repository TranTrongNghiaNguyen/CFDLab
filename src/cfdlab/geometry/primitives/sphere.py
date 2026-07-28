"""
Sphere primitive.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..primitive import Primitive


@dataclass(slots=True)
class Sphere(Primitive):

    radius: float

    center: tuple[float, float, float] = (
        0.0,
        0.0,
        0.0,
    )

    @property
    def primitive_type(self) -> str:

        return "sphere"

    @property
    def dimension(self) -> int:

        return 3