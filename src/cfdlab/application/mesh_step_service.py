"""Application service for mesh workflow step."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.mesh_generation_service import (
    MeshGenerationService,
)
from cfdlab.application.workflow_step_service import (
    WorkflowStepService,
)


class MeshStepService(WorkflowStepService):
    """Workflow service for the mesh generation step."""

    def __init__(
        self,
        generation: MeshGenerationService,
    ) -> None:
        self._generation = generation

    def execute(
        self,
        context: ExecutionContext,
    ) -> None:
        """
        Execute the mesh generation workflow step.
        """

        if context.geometry is None:
            raise RuntimeError(
                "Workflow context does not contain a geometry."
            )

        mesh = self._generation.generate_from_geometry(
            geometry=context.geometry,
        )

        context.mesh = mesh

        context.project.generate_mesh(
            mesh.name,
        )