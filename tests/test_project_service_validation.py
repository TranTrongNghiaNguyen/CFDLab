"""Tests for project validation."""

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

def test_new_project_is_not_ready():

    service = create_service()

    project = service.create_project("Wing")

    report = service.validate_project(project.id)

    assert report["valid"] is False
    assert "geometry" in report["missing"]
    assert "mesh" in report["missing"]
    assert "physics" in report["missing"]
    assert "solver" in report["missing"]


def test_project_ready_after_required_objects():

    service = create_service()

    project = service.create_project("Wing")

    service.assign_geometry(project.id, "geometry-001")
    service.assign_mesh(project.id, "mesh-001")
    service.assign_physics(project.id, "physics-001")
    service.assign_solver(project.id, "solver-001")

    report = service.validate_project(project.id)

    assert report["valid"] is True
    assert report["missing"] == []


def test_validate_unknown_project():

    service = create_service()

    try:
        service.validate_project("missing")
    except ValueError:
        return

    assert False