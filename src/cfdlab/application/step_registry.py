"""Workflow step registry."""

from __future__ import annotations

from cfdlab.application.step_handler import StepHandler


class StepRegistry:
    """Registry of workflow step handlers."""

    def __init__(self) -> None:
        self._handlers: dict[str, StepHandler] = {}

    def register(
        self,
        step: str,
        handler: StepHandler,
    ) -> None:
        """Register a handler for a workflow step."""

        self._handlers[step] = handler

    def get(self, step: str) -> StepHandler:
        """Return the handler for a workflow step."""

        try:
            return self._handlers[step]
        except KeyError as exc:
            raise ValueError(
                f"No handler registered for workflow step: {step}"
            ) from exc

    def has(self, step: str) -> bool:
        """Return True if a handler is registered."""

        return step in self._handlers