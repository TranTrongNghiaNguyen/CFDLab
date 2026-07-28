"""Application service for reading CFD results."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.simulation_service import SimulationService
from cfdlab.application.workflow_step_service import WorkflowStepService


class ResultsStepService(WorkflowStepService):
    """Workflow service for reading CFD results."""

    def __init__(
        self,
        simulation_service: SimulationService,
    ) -> None:
        self._simulation_service = simulation_service

    def execute(
        self,
        context: ExecutionContext,
    ):
        """Read results from the configured backend."""

        return self._simulation_service.read_results(
            context.case_id,
        )