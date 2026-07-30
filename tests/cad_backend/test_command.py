# tests/cad_backend/test_command.py

from build123d import Cylinder

from cfdlab.cad_backend.build123d.session import (
    Build123dSession,
)
from cfdlab.cad_backend.command import (
    CADCommand,
)


def test_execute_command():

    session = Build123dSession()

    session.connect()

    command = CADCommand(
        target="Cylinder",
        kwargs={
            "radius": 10,
            "height": 20,
        },
    )

    result = session.execute(
        command,
    )

    assert isinstance(
        result,
        Cylinder,
    )


def test_command_defaults():

    command = CADCommand(
        target="Box",
    )

    assert command.args == ()

    assert command.kwargs == {}