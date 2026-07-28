# src/cfdlab/application/step_handler.py

"""Workflow step handler."""

from __future__ import annotations

from abc import ABC, abstractmethod

from cfdlab.application.execution_context import ExecutionContext


class StepHandler(ABC):
    """Base class for workflow step handlers."""

    @abstractmethod
    def execute(
        self,
        context: ExecutionContext,
    ) -> None:
        """Execute a workflow step."""
        ...