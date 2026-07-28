"""Application service for mesh operations."""

from __future__ import annotations

from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.model import MeshModel


class MeshService:
    """Application service for mesh management."""

    def __init__(self, mesh_manager: MeshManager) -> None:
        self._mesh_manager = mesh_manager

    def add_mesh(self, mesh: MeshModel) -> None:
        """Add a mesh to the repository."""
        self._mesh_manager.add(mesh)

    def get_mesh(self, name: str) -> MeshModel:
        """Retrieve a mesh by name."""
        return self._mesh_manager.get(name)

    def mesh_exists(self, name: str) -> bool:
        """Check whether a mesh exists."""
        return self._mesh_manager.exists(name)

    def mesh_count(self) -> int:
        """Return the number of meshes."""
        return self._mesh_manager.count()