from cfdlab.application import ExecutionContext
from cfdlab.application import NoOpStepHandler
from cfdlab.project import ProjectFactory

def test_noop_step_handler():

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id="case",
    )

    handler = NoOpStepHandler()

    handler.execute(context)