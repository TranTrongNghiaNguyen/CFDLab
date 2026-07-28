"""Tests for workflow executor."""

from cfdlab.application import (
    ExecutionContext,
    NoOpStepHandler,
    StepRegistry,
    WorkflowExecutor,
)
from cfdlab.workflow import WorkflowFactory
from cfdlab.workflow.model import CFDWorkflow
from cfdlab.project import ProjectFactory

import pytest

def create_executor() -> WorkflowExecutor:

    registry = StepRegistry()

    registry.register("geometry", NoOpStepHandler())
    registry.register("mesh", NoOpStepHandler())
    registry.register("solve", NoOpStepHandler())
    registry.register("results", NoOpStepHandler())

    return WorkflowExecutor(registry)


def create_context() -> ExecutionContext:

    project = ProjectFactory.create("Test Project")

    return ExecutionContext(
        project=project,
        case_id="case-1",
    )


def test_execute_workflow_returns_steps():

    workflow = WorkflowFactory.create("Default")

    executor = create_executor()

    steps = executor.execute(
        workflow,
        create_context(),
    )

    assert steps == [
        "geometry",
        "mesh",
        "solve",
        "results",
    ]


def test_execute_empty_workflow():

    workflow = CFDWorkflow(
        name="Empty",
    )

    executor = create_executor()

    assert executor.execute(
        workflow,
        create_context(),
    ) == []


def test_execute_updates_workflow_status():

    workflow = WorkflowFactory.create("Default")

    executor = create_executor()

    executor.execute(
        workflow,
        create_context(),
    )

    assert workflow.status == "completed"


def test_execute_unknown_step():

    workflow = WorkflowFactory.create("Default")

    workflow.add_step("unknown")

    executor = create_executor()

    with pytest.raises(ValueError):

        executor.execute(
            workflow,
            create_context(),
        )

    assert workflow.status == "failed"