"""
SU2 backend implementation.
"""

from __future__ import annotations

from typing import Any

from cfdlab.backends import (
    Backend,
    BackendDescriptor,
)

from .providers import (
    SU2ConfigProvider,
    SU2GeometryProvider,
    SU2ResultsProvider,
    SU2SolverProvider,
)
from .results import SU2Results
from .solver import SU2Solver


class SU2Backend(Backend):
    """
    Backend implementation for SU2.
    """

    def __init__(
        self,
        executable: str | None = None,
        solver: SU2Solver | None = None,
    ) -> None:

        self._solver = solver or SU2Solver(executable)

        #
        # Providers
        #
        self._geometry_provider = SU2GeometryProvider()
        self._config_provider = SU2ConfigProvider()

        self._solver_provider = SU2SolverProvider(
            self._solver,
            self._config_provider,
        )

        self._results_provider = SU2ResultsProvider()

        #
        # Temporary aliases for backward compatibility.
        # Can be removed once no callers access backend.solver/results.
        #
        self.solver = self._solver_provider
        self.results = self._results_provider

        self._descriptor = BackendDescriptor(
            name=self.name,
            geometry=self._geometry_provider,
            config=self._config_provider,
            solver=self._solver_provider,
            results=self._results_provider,
        )

    @property
    def name(self) -> str:
        return "su2"

    @property
    def descriptor(self) -> BackendDescriptor:
        return self._descriptor

    def write_case(
        self,
        case: Any,
    ) -> None:
        """
        Prepare all files required by SU2.
        """

        self._geometry_provider.prepare(case)
        self._config_provider.write(case)

    def run(
        self,
        case: Any,
    ) -> None:
        """
        Execute an SU2 simulation.
        """

        self._solver_provider.solve(case)

    def read_results(
        self,
        case: Any,
    ) -> SU2Results:
        """
        Read simulation results.
        """

        return self._results_provider.read(case)