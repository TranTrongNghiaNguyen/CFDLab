# src/cfdlab/application/execution/default_engine.py

from __future__ import annotations

from datetime import UTC, datetime

from .interfaces import ExecutionEngine
from .registry import ExecutionTaskExecutorRegistry
from .request import ExecutionRequest
from .result import ExecutionResult
from .status import ExecutionStatus


class DefaultExecutionEngine(ExecutionEngine):

    def __init__(
        self,
        registry: ExecutionTaskExecutorRegistry,
    ) -> None:

        self._registry = registry

    def execute(
        self,
        request: ExecutionRequest,
    ) -> ExecutionResult:

        started = datetime.now(UTC)

        executor = self._registry.resolve(request.task)

        outputs = executor.execute(
            request.task,
            request.context,
        )

        finished = datetime.now(UTC)

        return ExecutionResult(
            status=ExecutionStatus.SUCCEEDED,
            started_at=started,
            finished_at=finished,
            outputs=outputs,
        )