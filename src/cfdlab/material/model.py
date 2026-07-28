"""Material model."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(slots=True)
class MaterialModel:
    """Material model."""

    id: str = field(default_factory=lambda: str(uuid4()))