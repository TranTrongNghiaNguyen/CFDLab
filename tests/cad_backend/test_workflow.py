from build123d import Box
from build123d import Cylinder

from cfdlab.cad_backend.build123d.session import (
    Build123dSession,
)
from cfdlab.cad_backend.command import (
    CADCommand,
)
from cfdlab.cad_backend.workflow import (
    CADWorkflow,
)


def test_workflow():

    session = Build123dSession()

    session.connect()

    workflow = CADWorkflow()

    workflow.add(
        CADCommand(
            target="Box",
            kwargs={
                "length":1,
                "width":2,
                "height":3,
            },
        )
    )

    workflow.add(
        CADCommand(
            target="Cylinder",
            kwargs={
                "radius":5,
                "height":10,
            },
        )
    )

    results = workflow.run(
        session,
    )

    assert len(results) == 2

    assert isinstance(
        results[0],
        Box,
    )

    assert isinstance(
        results[1],
        Cylinder,
    )