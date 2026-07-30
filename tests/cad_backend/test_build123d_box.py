from build123d import Part

from cfdlab.cad_backend.build123d_backend import (
    Build123dBackend,
)
from cfdlab.geometry.primitives import Box


def test_build_box():

    backend = Build123dBackend()

    box = Box(
        name="box",
        length=1.0,
        width=2.0,
        height=3.0,
    )

    solid = backend.build(
        box,
    )

    assert isinstance(
        solid,
        Part,
    )