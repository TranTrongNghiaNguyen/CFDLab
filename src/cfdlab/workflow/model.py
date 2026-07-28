"""Workflow model."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(slots=True)
class CFDWorkflow:
    """CFD workflow."""

    name: str

    id: str = field(default_factory=lambda: str(uuid4()))

    project_id: str | None = None

    steps: list[str] = field(default_factory=list)

    status: str = "created"

    def attach_project(self, project_id: str) -> None:
        """Attach workflow to a project."""

        self.project_id = project_id

    def add_step(self, step: str) -> None:
        """Add a workflow step."""

        if step not in self.steps:
            self.steps.append(step)

    def remove_step(self, step: str) -> None:
        """Remove a workflow step."""

        if step in self.steps:
            self.steps.remove(step)

    def clear_steps(self) -> None:
        """Remove all workflow steps."""

        self.steps.clear()

    def has_step(self, step: str) -> bool:
        """Return True if the workflow contains a step."""

        return step in self.steps

    def start(self) -> None:
        """Mark workflow as running."""

        self.status = "running"

    def complete(self) -> None:
        """Mark workflow as completed."""

        self.status = "completed"

    def fail(self) -> None:
        """Mark workflow as failed."""

        self.status = "failed"