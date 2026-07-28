# src/cfdlab/application/execution/result.py

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from .status import ExecutionStatus


@dataclass(slots=True, frozen=True)
class ExecutionError:
    """
    Serializable execution error.
    """

    code: str
    message: str


@dataclass(slots=True)
class ExecutionResult:
    """
    Result returned by an ExecutionEngine.
    """

    status: ExecutionStatus

    started_at: datetime

    finished_at: datetime | None = None

    outputs: dict[str, Any] = field(default_factory=dict)

    errors: list[ExecutionError] = field(default_factory=list)