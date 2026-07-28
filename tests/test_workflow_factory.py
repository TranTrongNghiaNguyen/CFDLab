"""Tests for workflow factory."""

from cfdlab.workflow.factory import WorkflowFactory


def test_factory_create_workflow():
    workflow = WorkflowFactory.create("Default Workflow")

    assert workflow.name == "Default Workflow"