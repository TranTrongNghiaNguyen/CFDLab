"""Workflow step service."""

from __future__ import annotations

from abc import ABC, abstractmethod

from cfdlab.application.execution_context import ExecutionContext


class WorkflowStepService(ABC):
    """Base class for workflow step services."""

    @abstractmethod
    def execute(self, context: ExecutionContext) -> None:
        """Execute a workflow step."""