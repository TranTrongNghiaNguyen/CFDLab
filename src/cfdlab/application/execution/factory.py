from __future__ import annotations

from pathlib import Path

from .context import ExecutionContext
from .request import ExecutionRequest
from .task import ExecutionTask


class ExecutionRequestFactory:
    """
    Factory responsible for creating execution requests.
    """

    def create(
        self,
        task: ExecutionTask,
        *,
        working_directory: Path | None = None,
        environment: dict[str, str] | None = None,
        variables: dict[str, object] | None = None,
        metadata: dict[str, object] | None = None,
    ) -> ExecutionRequest:

        context = ExecutionContext(
            working_directory=working_directory,
            environment=environment or {},
            variables=variables or {},
        )

        return ExecutionRequest(
            task=task,
            context=context,
            metadata=metadata or {},
        )