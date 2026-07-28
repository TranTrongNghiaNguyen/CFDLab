"""Mesh generator."""

from __future__ import annotations

from cfdlab.mesh.gmsh_provider import GmshProvider
from cfdlab.mesh.model import MeshModel
from cfdlab.mesh.provider import MeshProvider


class MeshGenerator:
    """
    High-level mesh generation orchestrator.

    This class selects an appropriate mesh provider and delegates
    mesh generation to the selected backend.
    """

    def __init__(
        self,
        provider: MeshProvider | None = None,
    ) -> None:

        if provider is None:
            provider = GmshProvider()

        self._provider = provider

    @property
    def provider(self) -> MeshProvider:
        """Return current provider."""

        return self._provider

    def generate(
        self,
        geometry,
        *,
        options: dict | None = None,
    ) -> MeshModel:
        """
        Generate a mesh.

        Parameters
        ----------
        geometry
            CFDLab geometry object.

        options
            Backend options.

        Returns
        -------
        MeshModel
        """

        if options is None:
            options = {}

        return self._provider.generate_from_geometry(
            geometry=geometry,
            options=options,
        )