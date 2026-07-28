# tests/test_solver_capability.py

from cfdlab.solver.capability import SolverCapability


def test_solver_capability_contains_solve():
    """SolverCapability defines the SOLVE capability."""

    assert SolverCapability.SOLVE.name == "SOLVE"


def test_solver_capability_is_enum():
    """SolverCapability members are unique."""

    assert len(SolverCapability) == 1