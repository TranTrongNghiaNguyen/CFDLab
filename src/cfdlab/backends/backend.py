from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any
from .descriptor import BackendDescriptor

class Backend(ABC):
    """Abstract CFD backend."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Backend name."""

    @abstractmethod
    def write_case(self, case: Any) -> None:
        """Write solver input files."""

    @abstractmethod
    def run(self, case: Any) -> None:
        """Run the solver."""

    @abstractmethod
    def read_results(self, case: Any):
        """Read solver results."""

    @property
    @abstractmethod
    def descriptor(self) -> BackendDescriptor:
        """Return backend capabilities."""