"""Default workflow step handler."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.step_handler import StepHandler


class NoOpStepHandler(StepHandler):
    """A workflow step handler that performs no action."""

    def execute(self, context: ExecutionContext) -> None:
        """Execute the step."""

        _ = context