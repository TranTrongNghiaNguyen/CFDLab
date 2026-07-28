"""Tests for solver factory."""

from cfdlab.solver.factory import SolverFactory


def test_factory_create_solver():
    solver = SolverFactory.create("simpleFoam")

    assert solver.name == "simpleFoam"