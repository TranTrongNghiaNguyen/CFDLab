# src/cfdlab/providers/cad/provider.py

"""
CAD provider interface.
"""

from __future__ import annotations

from abc import abstractmethod
from pathlib import Path
from typing import Any

from cfdlab.providers.base import Provider
from cfdlab.providers.cad.capability import CADCapability


class CADProvider(Provider):
    """
    Base interface for CAD providers.

    A CAD provider orchestrates an external CAD system rather than
    implementing a CAD kernel itself.
    """

    _CAPABILITIES: frozenset[CADCapability] = frozenset()

    def supports(
        self,
        capability: CADCapability,
    ) -> bool:
        """
        Return whether this provider supports the given capability.
        """

        return capability in self._CAPABILITIES

    @abstractmethod
    def supported_import_formats(self) -> set[str]:
        """
        Return supported import formats.
        """

    @abstractmethod
    def supported_export_formats(self) -> set[str]:
        """
        Return supported export formats.
        """

    @abstractmethod
    def create(
        self,
        geometry: Any,
    ) -> Any:
        """
        Create CAD geometry.
        """

    @abstractmethod
    def import_file(
        self,
        path: Path,
    ) -> Any:
        """
        Import geometry from file.
        """

    @abstractmethod
    def export_file(
        self,
        model: Any,
        path: Path,
    ) -> None:
        """
        Export geometry to file.
        """