"""Simulation application service."""

from __future__ import annotations

from cfdlab.backends.registry import BackendRegistry
from cfdlab.case.manager import CaseManager


class SimulationService:
    """Application service for CFD simulations."""

    def __init__(
        self,
        case_manager: CaseManager,
        registry: BackendRegistry,
    ) -> None:
        """Initialize the simulation service."""

        self.case_manager = case_manager
        self.registry = registry

    def run_case(self, case_id: str) -> None:
        """
        Run a CFD case using its configured backend.
        """

        case = self.case_manager.get_case(case_id)

        if case is None:
            raise ValueError(f"Case '{case_id}' does not exist.")

        backend = self.registry.get(case.backend)

        backend.run(case)

    def read_results(self, case_id: str):
        """
        Read CFD results using the configured backend.
        """

        case = self.case_manager.get_case(case_id)

        if case is None:
            raise ValueError(f"Case '{case_id}' does not exist.")

        backend = self.registry.get(case.backend)

        return backend.read_results(case)