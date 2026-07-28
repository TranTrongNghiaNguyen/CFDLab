"""
Gmsh mesh provider.
"""

from __future__ import annotations

from cfdlab.mesh.capability import MeshCapability
from cfdlab.mesh.provider import MeshProvider


class GmshProvider(MeshProvider):
    """
    Mesh provider backed by Gmsh.
    """

    _CAPABILITIES = frozenset({
        MeshCapability.GENERATE,
        MeshCapability.IMPORT,
        MeshCapability.EXPORT,
    })

    @property
    def name(self) -> str:
        return "gmsh"

    def generate_from_geometry(
        self,
        geometry,
        options=None,
    ):
        raise NotImplementedError

    def import_file(
        self,
        filename,
    ):
        raise NotImplementedError

    def export_file(
        self,
        mesh,
        filename,
    ):
        raise NotImplementedError