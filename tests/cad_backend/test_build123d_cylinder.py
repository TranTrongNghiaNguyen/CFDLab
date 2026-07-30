from build123d import Part

from cfdlab.cad_backend.build123d_backend import (
    Build123dBackend,
)
from cfdlab.geometry.primitives import Cylinder


def test_build_cylinder():

    backend = Build123dBackend()

    cylinder = Cylinder(
        name="cylinder",
        radius=1.0,
        height=2.0,
    )

    part = backend.build(
        cylinder,
    )

    assert isinstance(
        part,
        Part,
    )