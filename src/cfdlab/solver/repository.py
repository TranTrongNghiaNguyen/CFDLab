"""Solver repository."""

from __future__ import annotations

from cfdlab.core.repository import BaseRepository
from cfdlab.solver.model import CFDSolver


class SolverRepository(BaseRepository[CFDSolver]):
    """Repository for CFD solvers."""

    pass