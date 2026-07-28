from datetime import datetime

from cfdlab.application.execution import (
    ExecutionFailure,
    ExecutionResult,
    ExecutionStatus,
)


def test_create_execution_failure():

    error = ExecutionFailure(
        code="E001",
        message="Boom",
    )

    assert error.code == "E001"
    assert error.message == "Boom"


def test_create_execution_result():

    started = datetime.now()

    result = ExecutionResult(
        status=ExecutionStatus.SUCCEEDED,
        started_at=started,
    )

    assert result.status is ExecutionStatus.SUCCEEDED
    assert result.started_at == started
    assert result.finished_at is None
    assert result.outputs == {}
    assert result.errors == []