from __future__ import annotations

from cfdlab.backends.descriptor import BackendDescriptor
from cfdlab.workflow.model import CFDWorkflow

from .workflow_validator import WorkflowValidator


class DefaultWorkflowValidator(WorkflowValidator):

    def validate(
        self,
        workflow: CFDWorkflow,
        backend: BackendDescriptor,
    ) -> None:

        for step in workflow.steps:

            match step:

                case "geometry":
                    if not backend.has_geometry:
                        raise RuntimeError(
                            "Backend does not support geometry."
                        )

                case "mesh":
                    if not backend.has_mesh:
                        raise RuntimeError(
                            "Backend does not support meshing."
                        )

                case "solve":
                    if not backend.has_solver:
                        raise RuntimeError(
                            "Backend does not support solving."
                        )

                case "results":
                    if not backend.has_results:
                        raise RuntimeError(
                            "Backend does not support reading results."
                        )