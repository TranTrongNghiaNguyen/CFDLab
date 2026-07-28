"""Solver factory."""

from __future__ import annotations

from cfdlab.solver.model import CFDSolver


class SolverFactory:
    """Factory for CFD solvers."""

    @staticmethod
    def create(name: str) -> CFDSolver:
        """Create a CFD solver."""

        return CFDSolver(name=name)