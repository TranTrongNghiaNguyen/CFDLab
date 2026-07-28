"""Solver manager."""

from __future__ import annotations

from cfdlab.solver.factory import SolverFactory
from cfdlab.solver.model import CFDSolver
from cfdlab.solver.repository import SolverRepository


class SolverManager:
    """Manager for CFD solvers."""

    def __init__(self) -> None:
        self._repository = SolverRepository()

    def create_solver(self, name: str) -> CFDSolver:
        """Create a CFD solver."""

        solver = SolverFactory.create(name)

        self._repository.add(solver)

        return solver

    def get_solver(self, solver_id: str) -> CFDSolver | None:
        """Get a CFD solver."""

        return self._repository.get(solver_id)

    def list_solvers(self) -> list[CFDSolver]:
        """List all CFD solvers."""

        return self._repository.get_all()

    def delete_solver(self, solver_id: str) -> None:
        """Delete a CFD solver."""

        self._repository.remove(solver_id)

    def clear_solvers(self) -> None:
        """Clear all CFD solvers."""

        self._repository.clear()