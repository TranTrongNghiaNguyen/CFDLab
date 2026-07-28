import pytest

from cfdlab.application.execution import (
    ExecutionTask,
    ExecutionTaskFactory,
)


class DummyTask(ExecutionTask):

    @property
    def name(self):
        return "dummy"

    def validate(self):
        pass


class DummyFactory(ExecutionTaskFactory):

    def create(
        self,
        source,
    ):
        return DummyTask()


def test_create_task():

    factory = DummyFactory()

    task = factory.create("mesh")

    assert isinstance(
        task,
        ExecutionTask,
    )

    assert task.name == "dummy"


def test_factory_is_abstract():

    with pytest.raises(TypeError):
        ExecutionTaskFactory()