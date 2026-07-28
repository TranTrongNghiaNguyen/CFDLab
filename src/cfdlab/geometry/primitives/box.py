"""
Box primitive.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..primitive import Primitive


@dataclass(slots=True)
class Box(Primitive):

    length: float

    width: float

    height: float

    origin: tuple[float, float, float] = (
        0.0,
        0.0,
        0.0,
    )

    @property
    def primitive_type(self) -> str:

        return "box"

    @property
    def dimension(self) -> int:

        return 3