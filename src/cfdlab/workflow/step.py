# src/cfdlab/workflow/step.py
"""Workflow step model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class WorkflowStep:
    """Workflow step."""

    name: str

    parameters: dict[str, Any] = field(default_factory=dict)

    def get(
        self,
        key: str,
        default: Any = None,
    ) -> Any:
        """Return a workflow parameter."""

        return self.parameters.get(
            key,
            default,
        )

    def has(
        self,
        key: str,
    ) -> bool:
        """Return True if a parameter exists."""

        return key in self.parameters