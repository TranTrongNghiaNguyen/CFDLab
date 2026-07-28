# src/cfdlab/application/execution/registry.py

from __future__ import annotations

from .executor import ExecutionTaskExecutor
from .task import ExecutionTask


class ExecutionTaskExecutorRegistry:
    """
    Registry of execution task executors.
    """

    def __init__(self) -> None:
        self._executors: list[ExecutionTaskExecutor] = []

    def register(
        self,
        executor: ExecutionTaskExecutor,
    ) -> None:
        self._executors.append(executor)

    def resolve(
        self,
        task: ExecutionTask,
    ) -> ExecutionTaskExecutor:

        for executor in self._executors:
            if executor.supports(task):
                return executor

        raise LookupError(
            f"No executor registered for task '{task.name}'."
        )