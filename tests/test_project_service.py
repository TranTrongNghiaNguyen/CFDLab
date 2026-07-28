"""Tests for project application service."""

import pytest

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

def test_create_project():
    service = create_service()

    project = service.create_project("Demo Project")

    assert project.name == "Demo Project"


def test_create_case_for_project():
    service = create_service()

    project = service.create_project("Demo")

    case = service.create_case(project.id, "Case A")

    assert case.project_id == project.id


def test_list_cases():
    service = create_service()

    project = service.create_project("Demo")

    service.create_case(project.id, "Case 1")
    service.create_case(project.id, "Case 2")

    cases = service.list_cases(project.id)

    assert len(cases) == 2


def test_create_case_invalid_project():
    service = create_service()

    with pytest.raises(ValueError):
        service.create_case("missing", "Case")


def test_create_case_updates_project():

    service = create_service()

    project = service.create_project("Demo")

    case = service.create_case(project.id, "Case A")

    assert case.project_id == project.id
    assert case.id in project.case_ids


def test_remove_case_from_project():

    service = create_service()

    project = service.create_project("Demo")

    case = service.create_case(project.id, "Case A")

    service.remove_case(project.id, case.id)

    assert case.id not in project.case_ids
    assert service.list_cases(project.id) == []


def test_remove_case_invalid_project():

    service = create_service()

    with pytest.raises(ValueError):
        service.remove_case("missing", "case")


def test_remove_case_invalid_case():

    service = create_service()

    project = service.create_project("Demo")

    with pytest.raises(ValueError):
        service.remove_case(project.id, "missing")


def test_create_execution_context():
    service = ProjectService()

    project = service.create_project(
        "Wing",
    )

    case = service.create_case(
        project.id,
        "Baseline",
    )

    context = service._create_context(
        project,
        case,
    )

    assert context.project is project
    assert context.case_id == case.id
    assert context.geometry is None