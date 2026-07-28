"""Abstract mesh provider."""

from __future__ import annotations

from abc import ABC, abstractmethod
from cfdlab.mesh.capability import MeshCapability
from cfdlab.providers.base import Provider
from cfdlab.geometry.model import GeometryModel
from cfdlab.mesh.model import MeshModel

class MeshProvider(Provider, ABC):
    """Base interface for mesh generation providers."""
    def generate(
        self,
        geometry=None,
        options=None,
    ):
        """
        Compatibility wrapper.

        Deprecated.
        """

        return self.generate_from_geometry(
            geometry,
            options,
        )

    @abstractmethod
    def generate_from_geometry(
        self,
        geometry: GeometryModel,
        options=None,
    ) -> MeshModel:
        """
        Generate a mesh from geometry.
        """

    _CAPABILITIES: frozenset[MeshCapability] = frozenset()

    def supports(
        self,
        capability: MeshCapability,
    ) -> bool:
        return capability in self._CAPABILITIES