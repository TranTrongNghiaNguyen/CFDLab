from cfdlab.application import (
    ExecutionContext,
    ResultsStepHandler,
)
from cfdlab.project import ProjectFactory


class DummyService:

    def __init__(self):
        self.called = False

    def execute(self, context):
        self.called = True


def test_results_handler_executes_service():

    service = DummyService()

    handler = ResultsStepHandler(service)

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id="case",
    )

    handler.execute(context)

    assert service.called