"""Case model."""

from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(slots=True)
class CFDCase:
    """CFD case."""

    name: str

    id: str = field(default_factory=lambda: str(uuid4()))
    project_id: str | None = None

    #
    # Geometry associated with this case.
    #
    geometry_id: str | None = None

    #
    # Solver backend used by this case.
    #
    backend: str = "su2"

    status: str = "created"