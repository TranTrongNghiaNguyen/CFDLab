"""Tests for workflow model."""

from cfdlab.workflow.model import CFDWorkflow


def test_workflow_has_uuid():
    workflow = CFDWorkflow(name="Default Workflow")

    assert isinstance(workflow.id, str)
    assert workflow.id


def test_workflow_name():
    workflow = CFDWorkflow(name="Default Workflow")

    assert workflow.name == "Default Workflow"


def test_attach_project():
    workflow = CFDWorkflow(name="Default Workflow")

    workflow.attach_project("project-1")

    assert workflow.project_id == "project-1"


def test_add_step():
    workflow = CFDWorkflow(name="Default Workflow")

    workflow.add_step("mesh")

    assert workflow.steps == ["mesh"]


def test_add_step_is_unique():
    workflow = CFDWorkflow(name="Default Workflow")

    workflow.add_step("mesh")
    workflow.add_step("mesh")

    assert workflow.steps == ["mesh"]


def test_remove_step():
    workflow = CFDWorkflow(name="Default Workflow")

    workflow.add_step("mesh")
    workflow.remove_step("mesh")

    assert workflow.steps == []


def test_clear_steps():
    workflow = CFDWorkflow(name="Default Workflow")

    workflow.add_step("geometry")
    workflow.add_step("mesh")
    workflow.add_step("solve")

    workflow.clear_steps()

    assert workflow.steps == []


def test_has_step():
    workflow = CFDWorkflow(name="Default Workflow")

    workflow.add_step("mesh")

    assert workflow.has_step("mesh") is True
    assert workflow.has_step("solve") is False


def test_workflow_lifecycle():

    workflow = CFDWorkflow(name="Default")

    assert workflow.status == "created"

    workflow.start()

    assert workflow.status == "running"

    workflow.complete()

    assert workflow.status == "completed"


def test_workflow_failed():

    workflow = CFDWorkflow(name="Default")

    workflow.fail()

    assert workflow.status == "failed"