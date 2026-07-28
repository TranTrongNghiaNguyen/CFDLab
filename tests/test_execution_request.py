from cfdlab.application.execution import (
    ExecutionContext,
    ExecutionRequest,
    ExecutionTask,
)


class DummyTask(ExecutionTask):

    @property
    def name(self) -> str:
        return "dummy"

    def validate(self) -> None:
        pass


def test_create_request():

    request = ExecutionRequest(
        task=DummyTask(),
        context=ExecutionContext(),
    )

    assert request.task.name == "dummy"
    assert request.context is not None