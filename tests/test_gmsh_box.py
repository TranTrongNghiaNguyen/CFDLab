import importlib.util

import pytest

from cfdlab.mesh.gmsh_provider import GmshProvider


@pytest.mark.skipif(
    importlib.util.find_spec("gmsh") is None,
    reason="gmsh Python package is not installed",
)
def test_generate_box():

    provider = GmshProvider()

    mesh = provider.generate_box(
        length=1.0,
        width=1.0,
        height=1.0,
        mesh_size=0.25,
    )

    assert mesh.name == "box"

    assert mesh.nodes.shape[1] == 3
    assert mesh.nodes.shape[0] > 0

    assert mesh.elements.size > 0