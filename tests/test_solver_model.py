"""Tests for solver model."""

from cfdlab.solver.model import CFDSolver


def test_solver_has_uuid():
    solver = CFDSolver(name="simpleFoam")

    assert isinstance(solver.id, str)
    assert solver.id


def test_solver_name():
    solver = CFDSolver(name="simpleFoam")

    assert solver.name == "simpleFoam"