"""Application service for mesh generation."""

from __future__ import annotations

from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.model import MeshModel
from cfdlab.mesh.provider import MeshProvider


class MeshGenerationService:
    """
    Application service responsible for mesh generation.

    This service coordinates mesh providers and the mesh repository.
    It does not implement any meshing algorithm itself.
    """

    def __init__(
        self,
        provider: MeshProvider,
        manager: MeshManager,
    ) -> None:
        self._provider = provider
        self._manager = manager

    def generate_from_geometry(
        self,
        geometry,
        *,
        options=None,
    ) -> MeshModel:
        """
        Generate a mesh from a geometry and store it.

        Parameters
        ----------
        geometry
            Geometry domain object.

        options
            Provider-specific meshing options.

        Returns
        -------
        MeshModel
        """

        mesh = self._provider.generate_from_geometry(
            geometry,
            options=options,
        )

        self._manager.add(mesh)

        return mesh