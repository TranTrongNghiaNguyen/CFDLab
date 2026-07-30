import pytest

from cfdlab.cad_backend.build123d_backend import (
    Build123dBackend,
)


class DummyGeometry:
    pass


def test_unknown_geometry():

    backend = Build123dBackend()

    with pytest.raises(TypeError):
        backend.build(
            DummyGeometry(),
        )