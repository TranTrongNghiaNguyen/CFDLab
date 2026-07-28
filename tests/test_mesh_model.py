import numpy as np

from cfdlab.mesh.model import MeshModel


def test_create_empty_mesh():
    mesh = MeshModel(name="mesh")

    assert mesh.name == "mesh"

    assert mesh.nodes.shape == (0, 3)

    assert mesh.elements.shape == (0, 0)

    assert mesh.metadata == {}