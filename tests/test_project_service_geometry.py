"""Tests for ProjectService geometry orchestration."""

from cfdlab.application.project_service import ProjectService
from cfdlab.application.step_registry import StepRegistry
from cfdlab.application.workflow_executor import WorkflowExecutor
from cfdlab.backends import BackendRegistry

def create_service() -> ProjectService:

    registry = StepRegistry()

    executor = WorkflowExecutor(registry)

    backends = BackendRegistry()

    return ProjectService(
        workflow_executor=executor,
        backend_registry=backends,
    )

def test_assign_geometry_to_project():

    service = create_service()

    project = service.create_project("Wing")

    service.assign_geometry(project.id, "geometry-001")

    updated = service.get_project(project.id)

    assert updated is not None
    assert updated.geometry_id == "geometry-001"


def test_assign_geometry_unknown_project():

    service = create_service()

    try:
        service.assign_geometry(
            "missing-project",
            "geometry-001",
        )
    except ValueError:
        return

    assert False, "Expected ValueError"