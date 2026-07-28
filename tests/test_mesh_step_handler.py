from cfdlab.application import (
    ExecutionContext,
    MeshStepHandler,
)
from cfdlab.project import ProjectFactory

class DummyService:

    def __init__(self):
        self.called = False

    def execute(self, context):
        self.called = True


def test_handler_executes_service():

    service = DummyService()

    handler = MeshStepHandler(service)

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id="case",
    )

    handler.execute(context)

    assert service.called