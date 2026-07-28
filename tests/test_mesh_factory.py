import numpy as np

from cfdlab.mesh.factory import MeshFactory
from cfdlab.mesh.model import MeshModel


def test_factory_creates_mesh():
    factory = MeshFactory()

    nodes = np.array(
        [
            [0.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
        ]
    )

    elements = np.array([[0, 1]])

    mesh = factory.create(
        name="mesh",
        nodes=nodes,
        elements=elements,
    )

    assert isinstance(mesh, MeshModel)

    assert mesh.name == "mesh"

    assert mesh.nodes is nodes

    assert mesh.elements is elements