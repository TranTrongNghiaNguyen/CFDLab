"""Tests for workflow repository."""

from cfdlab.workflow.factory import WorkflowFactory
from cfdlab.workflow.repository import WorkflowRepository


def test_add_workflow():
    repo = WorkflowRepository()

    workflow = WorkflowFactory.create("Default Workflow")

    repo.add(workflow)

    assert repo.exists(workflow.id)


def test_get_workflow():
    repo = WorkflowRepository()

    workflow = WorkflowFactory.create("Default Workflow")

    repo.add(workflow)

    assert repo.get(workflow.id) == workflow


def test_list_workflows():
    repo = WorkflowRepository()

    repo.add(WorkflowFactory.create("Workflow 1"))
    repo.add(WorkflowFactory.create("Workflow 2"))

    assert len(repo.get_all()) == 2


def test_remove_workflow():
    repo = WorkflowRepository()

    workflow = WorkflowFactory.create("Default Workflow")

    repo.add(workflow)

    repo.remove(workflow.id)

    assert not repo.exists(workflow.id)


def test_clear_workflows():
    repo = WorkflowRepository()

    repo.add(WorkflowFactory.create("Workflow 1"))
    repo.add(WorkflowFactory.create("Workflow 2"))

    repo.clear()

    assert repo.get_all() == []