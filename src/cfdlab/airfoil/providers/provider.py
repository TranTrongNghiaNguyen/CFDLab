"""
Abstract dataset provider.
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod

from pathlib import Path

from cfdlab.airfoil.metadata import AirfoilRecord


class DatasetProvider(ABC):
    """
    Base class for all dataset providers.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Provider name.
        """

    @abstractmethod
    def list(
        self,
    ) -> list[Path]:
        """
        Return all available airfoil files.
        """

    @abstractmethod
    def count(
        self,
    ) -> int:
        """
        Number of available airfoils.
        """

    @abstractmethod
    def get(
        self,
        name: str,
    ) -> Path | None:
        """
        Return one airfoil file.
        """

    @abstractmethod
    def exists(
        self,
        name: str,
    ) -> bool:
        """
        Check existence.
        """

    @abstractmethod
    def load_record(
        self,
        name: str,
    ) -> AirfoilRecord | None:
        """
        Return an AirfoilRecord.
        """