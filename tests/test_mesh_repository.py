import numpy as np

from cfdlab.mesh.factory import MeshFactory
from cfdlab.mesh.repository import MeshRepository


def test_repository_stores_mesh():
    factory = MeshFactory()
    repository = MeshRepository()

    mesh = factory.create(
        name="mesh",
        nodes=np.empty((0, 3)),
        elements=np.empty((0, 0), dtype=int),
    )

    repository.add(mesh)

    assert repository.exists("mesh")

    assert repository.count() == 1

    assert repository.get("mesh") is mesh