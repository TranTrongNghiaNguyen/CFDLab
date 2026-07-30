import pytest

from cfdlab.cad_backend.build123d_backend import (
    Build123dBackend,
)
from cfdlab.geometry.airfoil import Airfoil


def test_build_airfoil():

    backend = Build123dBackend()

    airfoil = Airfoil.naca(
        "2412",
    )

    with pytest.raises(
        NotImplementedError,
    ):
        backend.build(
            airfoil,
        )