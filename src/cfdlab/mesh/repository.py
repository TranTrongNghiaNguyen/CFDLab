from cfdlab.mesh.model import MeshModel


class MeshRepository:

    def __init__(self):
        self._meshes: dict[str, MeshModel] = {}

    def add(self, mesh: MeshModel):
        self._meshes[mesh.name] = mesh

    def get(self, name: str) -> MeshModel:
        return self._meshes[name]

    def exists(self, name: str) -> bool:
        return name in self._meshes

    def count(self) -> int:
        return len(self._meshes)