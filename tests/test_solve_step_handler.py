"""Tests for solve step handler."""

from cfdlab.application import (
    ExecutionContext,
    SolveStepHandler,
    WorkflowStepService,
)
from cfdlab.project import ProjectFactory


class DummyService(WorkflowStepService):

    def __init__(self):
        self.executed = False

    def execute(self, context):
        self.executed = True


def test_solve_step_handler():

    service = DummyService()

    handler = SolveStepHandler(service)

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id="case",
    )

    handler.execute(context)

    assert service.executed