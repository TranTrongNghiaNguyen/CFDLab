# src/cfdlab/application/execution/subprocess_executor.py

from __future__ import annotations

from cfdlab.system.subprocess_executor import SubprocessExecutor

from .context import ExecutionContext
from .executor import ExecutionTaskExecutor
from .subprocess_task import SubprocessTask
from .task import ExecutionTask


class SubprocessTaskExecutor(ExecutionTaskExecutor):
    """
    Executes SubprocessTask instances.
    """

    def __init__(self) -> None:
        self._executor = SubprocessExecutor()

    def supports(
        self,
        task: ExecutionTask,
    ) -> bool:
        return isinstance(task, SubprocessTask)

    def execute(
        self,
        task: ExecutionTask,
        context: ExecutionContext,
    ) -> dict[str, object]:

        assert isinstance(task, SubprocessTask)

        result = self._executor.execute(
            task.command,
            cwd=task.cwd,
            env=task.env,
            timeout=task.timeout,
        )

        return {
            "process": result,
        }