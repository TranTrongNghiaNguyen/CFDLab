"""Application service for geometry workflow step."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.workflow_step_service import WorkflowStepService
from cfdlab.geometry.manager import GeometryManager


class GeometryStepService(WorkflowStepService):
    """Workflow service for the geometry step."""

    def __init__(
        self,
        geometry_manager: GeometryManager,
    ) -> None:
        self._geometry_manager = geometry_manager

    def execute(
        self,
        context: ExecutionContext,
    ) -> None:

        project = context.project

        if project.geometry_id is None:
            raise RuntimeError(
                "Project has no geometry assigned."
            )

        if not self._geometry_manager.exists(
            project.geometry_id,
        ):
            raise RuntimeError(
                f"Geometry '{project.geometry_id}' does not exist."
            )

        context.geometry = self._geometry_manager.get(
            project.geometry_id,
        )