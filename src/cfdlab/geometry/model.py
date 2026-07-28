"""
Geometry domain model.
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class GeometryModel(ABC):
    """
    Base geometry model.
    """

    name: str

    metadata: dict[str, Any] = field(
        default_factory=dict,
        kw_only=True,
    )

    @property
    @abstractmethod
    def dimension(self) -> int:
        """
        Geometry dimension.
        """

    def __repr__(self) -> str:

        return (
            f"{type(self).__name__}"
            f"(name={self.name!r}, "
            f"dimension={self.dimension})"
        )