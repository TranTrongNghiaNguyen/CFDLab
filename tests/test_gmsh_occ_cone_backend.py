import gmsh
import pytest


def test_occ_can_create_sharp_cone():

    gmsh.initialize()

    try:

        gmsh.model.add("cone")

        gmsh.model.occ.addCone(
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            2.0,
            1.0,
            0.0,
        )

        gmsh.model.occ.synchronize()

    finally:

        gmsh.finalize()