from build123d import Part

from cfdlab.cad_backend.build123d_backend import (
    Build123dBackend,
)
from cfdlab.geometry.primitives import Sphere


def test_build_sphere():

    backend = Build123dBackend()

    sphere = Sphere(
        name="sphere",
        radius=1.0,
    )

    solid = backend.build(
        sphere,
    )

    assert isinstance(
        solid,
        Part,
    )