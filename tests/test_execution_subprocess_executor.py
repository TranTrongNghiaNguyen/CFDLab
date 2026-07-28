import sys

from cfdlab.application.execution.context import ExecutionContext
from cfdlab.application.execution.subprocess_executor import (
    SubprocessTaskExecutor,
)
from cfdlab.application.execution.subprocess_task import (
    SubprocessTask,
)


def test_execute_returns_process_result() -> None:
    executor = SubprocessTaskExecutor()

    task = SubprocessTask(
        [
            sys.executable,
            "-c",
            "print('hello')",
        ]
    )

    outputs = executor.execute(
        task,
        ExecutionContext(),
    )

    result = outputs["process"]

    assert result.succeeded
    assert result.stdout.strip() == "hello"