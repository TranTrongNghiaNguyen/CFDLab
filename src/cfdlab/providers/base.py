"""
Base provider interface.
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod


class Provider(ABC):
    """
    Base provider interface.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Provider name.
        """

    @property
    def version(self) -> str:
        return "unknown"

    @property
    def backend(self) -> str:
        return self.name

    @property
    def category(self) -> str:
        """
        Provider category.

        Examples
        --------
        geometry
        mesh
        solver
        results
        translator
        """
        return "general"

    @abstractmethod
    def available(self) -> bool:
        """
        Return True if backend is available.
        """

    def load(self):
        """
        Optional lazy loader.

        Providers that depend on external libraries may
        override this method.
        """
        return None