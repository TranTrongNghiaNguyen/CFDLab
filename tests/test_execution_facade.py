from datetime import datetime

from cfdlab.application.execution import (
    ExecutionContext,
    ExecutionFacade,
    ExecutionRequest,
    ExecutionResult,
    ExecutionStatus,
    ExecutionTask,
)
from cfdlab.application.execution.interfaces import ExecutionEngine


class DummyTask(ExecutionTask):

    @property
    def name(self):
        return "dummy"

    def validate(self):
        pass


class DummyEngine(ExecutionEngine):

    def execute(self, request):
        return ExecutionResult(
            status=ExecutionStatus.SUCCEEDED,
            started_at=datetime.now(),
        )


def test_facade_delegates_to_engine():

    facade = ExecutionFacade(
        DummyEngine(),
    )

    result = facade.execute(
        ExecutionRequest(
            task=DummyTask(),
            context=ExecutionContext(),
        )
    )

    assert result.status is ExecutionStatus.SUCCEEDED