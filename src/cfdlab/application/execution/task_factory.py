from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from .task import ExecutionTask


class ExecutionTaskFactory(ABC):
    """
    Factory responsible for creating execution tasks from
    higher-level application objects.
    """

    @abstractmethod
    def create(
        self,
        source: Any,
    ) -> ExecutionTask:
        """
        Create an execution task.

        Parameters
        ----------
        source:
            Application-specific object (workflow step,
            command, DTO, etc.).
        """