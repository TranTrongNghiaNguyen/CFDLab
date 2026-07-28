# src/cfdlab/application/execution/events.py

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .status import ExecutionStatus


@dataclass(slots=True)
class ExecutionEvent:
    """
    Base execution event.
    """

    execution_id: str
    timestamp: datetime


@dataclass(slots=True)
class ExecutionStarted(ExecutionEvent):
    pass


@dataclass(slots=True)
class ExecutionProgress(ExecutionEvent):
    progress: float


@dataclass(slots=True)
class ExecutionFinished(ExecutionEvent):
    status: ExecutionStatus


@dataclass(slots=True)
class ExecutionFailed(ExecutionEvent):
    reason: str