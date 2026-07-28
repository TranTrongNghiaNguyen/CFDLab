import numpy as np

from cfdlab.application import MeshService
from cfdlab.mesh.factory import MeshFactory
from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.repository import MeshRepository


def create_service() -> MeshService:

    repository = MeshRepository()

    manager = MeshManager(repository)

    return MeshService(manager)


def test_add_mesh():

    service = create_service()

    mesh = MeshFactory().create(
        name="mesh",
        nodes=np.empty((0, 3)),
        elements=np.empty((0, 0), dtype=int),
    )

    service.add_mesh(mesh)

    assert service.mesh_exists("mesh")

    assert service.mesh_count() == 1


def test_get_mesh():

    service = create_service()

    mesh = MeshFactory().create(
        name="mesh",
        nodes=np.empty((0, 3)),
        elements=np.empty((0, 0), dtype=int),
    )

    service.add_mesh(mesh)

    retrieved = service.get_mesh("mesh")

    assert retrieved is mesh