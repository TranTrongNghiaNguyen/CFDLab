"""Tests for workflow manager."""

from cfdlab.workflow.manager import WorkflowManager


def test_create_workflow():
    manager = WorkflowManager()

    workflow = manager.create_workflow("Default Workflow")

    assert workflow.name == "Default Workflow"


def test_get_workflow():
    manager = WorkflowManager()

    workflow = manager.create_workflow("Default Workflow")

    assert manager.get_workflow(workflow.id) == workflow


def test_list_workflows():
    manager = WorkflowManager()

    manager.create_workflow("Workflow 1")
    manager.create_workflow("Workflow 2")

    assert len(manager.list_workflows()) == 2


def test_delete_workflow():
    manager = WorkflowManager()

    workflow = manager.create_workflow("Default Workflow")

    manager.delete_workflow(workflow.id)

    assert manager.get_workflow(workflow.id) is None


def test_clear_workflows():
    manager = WorkflowManager()

    manager.create_workflow("Workflow 1")
    manager.create_workflow("Workflow 2")

    manager.clear_workflows()

    assert manager.list_workflows() == []