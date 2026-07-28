from cfdlab.application.execution import (
    ExecutionContext,
    ExecutionRequest,
    ExecutionResult,
    ExecutionStatus,
    ExecutionTask,
)
from cfdlab.application.execution.interfaces import (
    ExecutionEngine,
)

from datetime import datetime


class DummyTask(ExecutionTask):

    @property
    def name(self):
        return "dummy"

    def validate(self):
        self.validated = True


class DummyEngine(ExecutionEngine):

    def __init__(self):
        self.calls = []

    def validate(self, request):
        self.calls.append("validate")

    def prepare(self, request):
        self.calls.append("prepare")

    def execute(self, request):
        self.calls.append("execute")

        return ExecutionResult(
            status=ExecutionStatus.SUCCEEDED,
            started_at=datetime.now(),
        )

    def cleanup(self, request):
        self.calls.append("cleanup")


def test_run_calls_template_methods():

    engine = DummyEngine()

    request = ExecutionRequest(
        task=DummyTask(),
        context=ExecutionContext(),
    )

    engine.run(request)

    assert engine.calls == [
        "validate",
        "prepare",
        "execute",
        "cleanup",
    ]