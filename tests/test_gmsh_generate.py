import numpy as np

from cfdlab.mesh.gmsh_provider import GmshProvider


def test_generate_returns_mesh():

    provider = GmshProvider()

    mesh = provider.generate(None)

    assert mesh.name == "gmsh_mesh"

    assert mesh.nodes.shape == (0, 3)

    assert mesh.elements.shape == (0, 0)