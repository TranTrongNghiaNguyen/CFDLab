"""Workflow executor."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.step_registry import StepRegistry
from cfdlab.workflow.model import CFDWorkflow
from cfdlab.project.model import CFDProject


class WorkflowExecutor:
    """Execute CFD workflows."""

    def __init__(self, registry: StepRegistry) -> None:
        """Initialize the workflow executor."""

        self._registry = registry

    def execute(
        self,
        workflow: CFDWorkflow,
        context: ExecutionContext,
        until: str | None = None,
    ) -> list[str]:
        """Execute a workflow."""

        workflow.start()

        try:

            executed: list[str] = []

            for step in workflow.steps:
                handler = self._registry.get(step)

                handler.execute(context)

                executed.append(step)

                if until == step:
                    break

            workflow.complete()

            return executed

        except Exception:

            workflow.fail()
            raise