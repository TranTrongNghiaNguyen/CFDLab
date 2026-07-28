# src/cfdlab/application/execution/status.py

from __future__ import annotations

from enum import Enum


class ExecutionStatus(str, Enum):
    """
    Lifecycle status of an execution.
    """

    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"

    SUCCEEDED = "succeeded"

    FAILED = "failed"

    CANCELLED = "cancelled"