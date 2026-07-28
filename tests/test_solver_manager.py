"""Tests for solver manager."""

from cfdlab.solver.manager import SolverManager


def test_create_solver():
    manager = SolverManager()

    solver = manager.create_solver("simpleFoam")

    assert solver.name == "simpleFoam"


def test_get_solver():
    manager = SolverManager()

    solver = manager.create_solver("simpleFoam")

    assert manager.get_solver(solver.id) == solver


def test_list_solvers():
    manager = SolverManager()

    manager.create_solver("simpleFoam")
    manager.create_solver("pimpleFoam")

    assert len(manager.list_solvers()) == 2


def test_delete_solver():
    manager = SolverManager()

    solver = manager.create_solver("simpleFoam")

    manager.delete_solver(solver.id)

    assert manager.get_solver(solver.id) is None


def test_clear_solvers():
    manager = SolverManager()

    manager.create_solver("simpleFoam")
    manager.create_solver("pimpleFoam")

    manager.clear_solvers()

    assert manager.list_solvers() == []