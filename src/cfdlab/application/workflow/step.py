from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True, frozen=True)
class WorkflowStep:
    """
    Immutable workflow step definition.
    """

    name: str

    task: str | None = None

    provider: str | None = None

    parameters: dict[str, Any] = field(default_factory=dict)

    metadata: dict[str, Any] = field(default_factory=dict)