from build123d import Part

from cfdlab.cad_backend.build123d_backend import (
    Build123dBackend,
)
from cfdlab.geometry.primitives import Cone


def test_build_cone():

    backend = Build123dBackend()

    cone = Cone(
        name="cone",
        bottom_radius=2.0,
        top_radius=1.0,
        height=3.0,
    )

    solid = backend.build(
        cone,
    )

    assert isinstance(
        solid,
        Part,
    )