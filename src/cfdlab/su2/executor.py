# src/cfdlab/su2/executor.py

from __future__ import annotations

from cfdlab.application.execution.context import ExecutionContext
from cfdlab.application.execution.executor import ExecutionTaskExecutor
from cfdlab.application.execution.task import ExecutionTask
from cfdlab.system.subprocess_executor import SubprocessExecutor

from .task import SU2Task


class SU2TaskExecutor(ExecutionTaskExecutor):

    def __init__(self) -> None:
        self._executor = SubprocessExecutor()

    def supports(
        self,
        task: ExecutionTask,
    ) -> bool:
        return isinstance(task, SU2Task)

    def execute(
        self,
        task: ExecutionTask,
        context: ExecutionContext,
    ) -> dict[str, object]:

        assert isinstance(task, SU2Task)

        process = self._executor.execute(
            task.command,
            cwd=task.cwd,
            env=task.env,
            timeout=task.timeout,
        )

        return {
            "process": process,
        }