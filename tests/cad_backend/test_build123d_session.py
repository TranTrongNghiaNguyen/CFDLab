from build123d import Cylinder

from cfdlab.cad_backend.build123d.session import (
    Build123dSession,
)


def test_invoke_cylinder():

    session = Build123dSession()

    session.connect()

    result = session.invoke(
        "Cylinder",
        radius=10,
        height=20,
    )

    assert isinstance(
        result,
        Cylinder,
    )