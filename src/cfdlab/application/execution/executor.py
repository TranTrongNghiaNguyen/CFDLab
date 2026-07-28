# src/cfdlab/application/execution/executor.py

from __future__ import annotations

from abc import ABC
from abc import abstractmethod

from .context import ExecutionContext
from .task import ExecutionTask


class ExecutionTaskExecutor(ABC):
    """
    Executes one specific ExecutionTask type.
    """

    @abstractmethod
    def supports(
        self,
        task: ExecutionTask,
    ) -> bool:
        """
        Return True if this executor can execute the task.
        """

    @abstractmethod
    def execute(
        self,
        task: ExecutionTask,
        context: ExecutionContext,
    ) -> dict[str, object]:
        """
        Execute task.
        """