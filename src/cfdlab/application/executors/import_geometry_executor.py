# src/cfdlab/application/execution/executors/import_geometry_executor.py

from __future__ import annotations

from cfdlab.application.execution import (
    ExecutionContext,
    ExecutionTask,
)
from cfdlab.application.execution.executor import ExecutionTaskExecutor

from ..tasks.import_geometry_task import ImportGeometryTask


class ImportGeometryExecutor(ExecutionTaskExecutor):

    def __init__(
        self,
        provider,
    ) -> None:
        self._provider = provider

    def supports(
        self,
        task: ExecutionTask,
    ) -> bool:
        return isinstance(
            task,
            ImportGeometryTask,
        )

    def execute(
        self,
        task: ImportGeometryTask,
        context: ExecutionContext,
    ):
        return self._provider.import_geometry(
            task.filename,
        )