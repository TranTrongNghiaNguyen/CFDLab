"""Tests for execution context."""

from cfdlab.application import ExecutionContext
from cfdlab.project import ProjectFactory

def test_create_execution_context():



    project = ProjectFactory.create("Project")

    context = ExecutionContext(
        project=project,
        case_id="case-1",
    )

    assert context.project is project
    assert context.case_id == "case-1"