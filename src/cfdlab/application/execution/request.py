# src/cfdlab/application/execution/request.py

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .context import ExecutionContext
from .task import ExecutionTask


@dataclass(slots=True)
class ExecutionRequest:
    """
    Immutable execution input passed to an ExecutionEngine.
    """

    task: ExecutionTask
    context: ExecutionContext
    metadata: dict[str, Any] = field(default_factory=dict)