import importlib.util

import pytest

from cfdlab.mesh.gmsh_provider import GmshProvider


@pytest.mark.skipif(
    importlib.util.find_spec("gmsh") is None,
    reason="gmsh Python package is not installed",
)
def test_generate_returns_mesh():

    provider = GmshProvider()

    mesh = provider.generate()

    assert mesh.name == "gmsh_mesh"