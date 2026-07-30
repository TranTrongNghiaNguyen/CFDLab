"""Results provider abstraction."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ResultsProvider(ABC):
    """Abstract results provider."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name."""

    @abstractmethod
    def read(
        self,
        case: Any,
    ) -> Any:
        """
        Read simulation results.
        """

    @abstractmethod
    def export(
        self,
        results: Any,
        destination: str,
    ) -> None:
        """
        Export results.
        """