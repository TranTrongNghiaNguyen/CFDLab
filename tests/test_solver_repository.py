"""Tests for solver repository."""

from cfdlab.solver.factory import SolverFactory
from cfdlab.solver.repository import SolverRepository


def test_add_solver():
    repo = SolverRepository()

    solver = SolverFactory.create("simpleFoam")

    repo.add(solver)

    assert repo.exists(solver.id)


def test_get_solver():
    repo = SolverRepository()

    solver = SolverFactory.create("simpleFoam")

    repo.add(solver)

    assert repo.get(solver.id) == solver


def test_list_solvers():
    repo = SolverRepository()

    repo.add(SolverFactory.create("simpleFoam"))
    repo.add(SolverFactory.create("pimpleFoam"))

    assert len(repo.get_all()) == 2


def test_remove_solver():
    repo = SolverRepository()

    solver = SolverFactory.create("simpleFoam")

    repo.add(solver)

    repo.remove(solver.id)

    assert not repo.exists(solver.id)


def test_clear_solvers():
    repo = SolverRepository()

    repo.add(SolverFactory.create("simpleFoam"))
    repo.add(SolverFactory.create("pimpleFoam"))

    repo.clear()

    assert repo.get_all() == []