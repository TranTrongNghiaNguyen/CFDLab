from __future__ import annotations


class StepCapabilityRegistry:
    """Maps workflow steps to backend capabilities."""

    def __init__(self) -> None:
        self._capabilities: dict[str, str] = {}

    def register(
        self,
        step: str,
        capability: str,
    ) -> None:
        self._capabilities[step] = capability

    def get(
        self,
        step: str,
    ) -> str | None:
        return self._capabilities.get(step)