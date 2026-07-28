"""Tests for solve step service."""

from cfdlab.application import (
    ExecutionContext,
    SolveStepService,
)
from cfdlab.project import ProjectFactory


class FakeSimulationService:

    def __init__(self):
        self.case_id = None

    def run_case(self, case_id: str) -> None:
        self.case_id = case_id


def test_solve_step_service_runs_case():

    simulation = FakeSimulationService()

    service = SolveStepService(simulation)

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id="case-123",
    )

    service.execute(context)

    assert simulation.case_id == "case-123"