from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class GeometryModel:
    """
    Geometry model managed by CFDLab.

    The underlying geometry object belongs to the active CAD backend
    (Build123D, NX, FreeCAD, ...).
    """

    name: str = ""
    source: str = ""
    metadata: dict = field(default_factory=dict)
    geometry: Any = field(
    default=None,
    repr=False,
    compare=False,
    )

    def to_dict(self) -> dict:
        """Serialize the model metadata.

        Note:
            The backend geometry object is intentionally excluded because it
            may not be serializable (e.g. OpenCASCADE, CGAL, SISL objects).
        """
        return {
            "name": self.name,
            "source": self.source,
            "metadata": dict(self.metadata),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "GeometryModel":
        """Create a GeometryModel from a dictionary."""
        return cls(
            name=data.get("name", ""),
            source=data.get("source", ""),
            metadata=dict(data.get("metadata", {})),
        )