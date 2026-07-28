# src/cfdlab/system/process.py

"""Operating-system process execution result."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta


@dataclass(slots=True, frozen=True)
class ProcessResult:
    """
    Result of executing an operating-system process.
    """

    command: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str
    duration: timedelta

    @property
    def succeeded(self) -> bool:
        """Return True if the process exited successfully."""
        return self.returncode == 0