from pathlib import Path

from cfdlab.application.execution import (
    ExecutionRequestFactory,
    ExecutionTask,
)


class DummyTask(ExecutionTask):

    @property
    def name(self):
        return "dummy"

    def validate(self):
        pass


def test_create_request():

    factory = ExecutionRequestFactory()

    request = factory.create(
        DummyTask(),
        working_directory=Path("/tmp"),
        environment={
            "OMP_NUM_THREADS": "4",
        },
        variables={
            "case": "airfoil",
        },
        metadata={
            "solver": "simpleFoam",
        },
    )

    assert request.task.name == "dummy"

    assert request.context.working_directory == Path("/tmp")

    assert request.context.environment["OMP_NUM_THREADS"] == "4"

    assert request.context.variables["case"] == "airfoil"

    assert request.metadata["solver"] == "simpleFoam"