"""Workflow manager."""

from __future__ import annotations

from cfdlab.workflow.factory import WorkflowFactory
from cfdlab.workflow.model import CFDWorkflow
from cfdlab.workflow.repository import WorkflowRepository


class WorkflowManager:
    """Manager for CFD workflows."""

    def __init__(self) -> None:
        self._repository = WorkflowRepository()

    def create_workflow(self, name: str) -> CFDWorkflow:
        """Create a CFD workflow."""

        workflow = WorkflowFactory.create(name)

        self._repository.add(workflow)

        return workflow

    def get_workflow(self, workflow_id: str) -> CFDWorkflow | None:
        """Get a CFD workflow."""

        return self._repository.get(workflow_id)

    def list_workflows(self) -> list[CFDWorkflow]:
        """List all CFD workflows."""

        return self._repository.get_all()

    def delete_workflow(self, workflow_id: str) -> None:
        """Delete a CFD workflow."""

        self._repository.remove(workflow_id)

    def clear_workflows(self) -> None:
        """Clear all CFD workflows."""

        self._repository.clear()