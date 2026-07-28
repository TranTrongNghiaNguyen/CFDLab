from cfdlab.application.execution import (
    ExecutionContext,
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
    def name(self) -> str:
        return "dummy"

    def validate(self) -> None:
        pass


class DummyExecutor(ExecutionTaskExecutor):

    def supports(
        self,
        task,
    ) -> bool:
        return isinstance(task, DummyTask)

    def execute(
        self,
        task,
        context: ExecutionContext,
    ):
        return {}


def test_register_and_resolve_executor():

    registry = ExecutionTaskExecutorRegistry()

    executor = DummyExecutor()

    registry.register(executor)

    assert registry.resolve(DummyTask()) is executor


def test_resolve_unknown_executor():

    registry = ExecutionTaskExecutorRegistry()

    try:
        registry.resolve(DummyTask())
    except LookupError:
        return

    assert False