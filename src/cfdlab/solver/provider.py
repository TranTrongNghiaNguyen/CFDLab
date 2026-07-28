"""Solver provider abstraction."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any
from cfdlab.providers.base import Provider
from cfdlab.solver.capability import SolverCapability


class SolverProvider(Provider):
    """Abstract interface implemented by solver providers."""

    _CAPABILITIES = frozenset()

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name."""

    @abstractmethod
    def write_case(self, case: Any) -> None:
        """
        Generate solver input from a CFD case.
        """

    @abstractmethod
    def run(self, case: Any) -> None:
        """
        Execute a CFD simulation.
        """

    @abstractmethod
    def read_results(self, case: Any) -> Any:
        """
        Read solver results.
        """

    def supports(
        self,
        capability: SolverCapability,
    ) -> bool:
        """Return whether this provider supports a capability."""

        return capability in self._CAPABILITIES