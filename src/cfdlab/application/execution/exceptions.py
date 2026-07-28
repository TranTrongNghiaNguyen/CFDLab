# src/cfdlab/application/execution/exceptions.py

from __future__ import annotations


class ExecutionError(Exception):
    """
    Base execution exception.
    """


class ExecutionValidationError(ExecutionError):
    """
    Raised when an execution task is invalid.
    """


class ExecutionCancelledError(ExecutionError):
    """
    Raised when an execution is cancelled.
    """