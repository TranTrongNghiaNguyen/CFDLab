from cfdlab.mesh.model import MeshModel
from cfdlab.mesh.repository import MeshRepository


class MeshManager:

    def __init__(self, repository: MeshRepository):
        self._repository = repository

    def add(self, mesh: MeshModel):
        self._repository.add(mesh)

    def get(self, name: str) -> MeshModel:
        return self._repository.get(name)

    def exists(self, name: str) -> bool:
        return self._repository.exists(name)

    def count(self) -> int:
        return self._repository.count()