"""Solve workflow step service."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.simulation_service import SimulationService
from cfdlab.application.workflow_step_service import WorkflowStepService


class SolveStepService(WorkflowStepService):
    """Workflow service for the solve step."""

    def __init__(
        self,
        simulation_service: SimulationService,
    ) -> None:
        self._simulation_service = simulation_service

    def execute(
        self,
        context: ExecutionContext,
    ) -> None:
        """Execute the solve step."""

        self._simulation_service.run_case(
            context.case_id,
        )