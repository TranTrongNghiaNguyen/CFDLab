from cfdlab.application.execution import (
    DefaultExecutionEngine,
    ExecutionContext,
    ExecutionRequest,
    ExecutionResult,
    ExecutionStatus,
    ExecutionTask,
)
from cfdlab.application.execution.executor import (
    ExecutionTaskExecutor,
)
from cfdlab.application.execution.registry import (
    ExecutionTaskExecutorRegistry,
)


class DummyTask(ExecutionTask):

    @property
    def name(self):
        return "dummy"

    def validate(self):
        pass


class DummyExecutor(ExecutionTaskExecutor):

    def supports(self, task):
        return isinstance(task, DummyTask)

    def execute(
        self,
        task,
        context,
    ):
        return {
            "answer": 42,
        }


def test_engine_dispatches_executor():

    registry = ExecutionTaskExecutorRegistry()

    registry.register(
        DummyExecutor(),
    )

    engine = DefaultExecutionEngine(
        registry,
    )

    result = engine.run(
        ExecutionRequest(
            task=DummyTask(),
            context=ExecutionContext(),
        )
    )

    assert isinstance(
        result,
        ExecutionResult,
    )

    assert result.status is ExecutionStatus.SUCCEEDED

    assert result.outputs["answer"] == 42

    assert result.finished_at is not None