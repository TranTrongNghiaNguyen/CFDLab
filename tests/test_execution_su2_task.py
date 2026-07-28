from pathlib import Path

import pytest

from cfdlab.application.execution.su2_task import SU2Task


def test_name() -> None:

    task = SU2Task(
        Path("config.cfg"),
    )

    assert task.name == "SU2_CFD"


def test_configuration_property() -> None:

    configuration = Path("config.cfg")

    task = SU2Task(configuration)

    assert task.configuration == configuration


def test_validate_missing_configuration() -> None:

    task = SU2Task(
        Path("does-not-exist.cfg"),
    )

    with pytest.raises(FileNotFoundError):
        task.validate()