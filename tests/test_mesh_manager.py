import numpy as np

from cfdlab.mesh.factory import MeshFactory
from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.repository import MeshRepository


def test_manager_adds_mesh():
    repository = MeshRepository()
    manager = MeshManager(repository)
    factory = MeshFactory()

    mesh = factory.create(
        name="mesh",
        nodes=np.empty((0, 3)),
        elements=np.empty((0, 0), dtype=int),
    )

    manager.add(mesh)

    assert repository.exists("mesh")
    assert repository.count() == 1