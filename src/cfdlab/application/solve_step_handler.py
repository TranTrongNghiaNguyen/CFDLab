"""Solve workflow step handler."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.step_handler import StepHandler
from cfdlab.application.workflow_step_service import WorkflowStepService


class SolveStepHandler(StepHandler):
    """Workflow handler for the solve step."""

    def __init__(
        self,
        service: WorkflowStepService,
    ) -> None:
        self._service = service

    def execute(
        self,
        context: ExecutionContext,
    ) -> None:
        """Execute the workflow step."""

        self._service.execute(context)