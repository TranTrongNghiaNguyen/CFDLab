"""Tests for results repository."""

from cfdlab.results.factory import ResultsFactory
from cfdlab.results.repository import ResultsRepository


def test_add_results():
    repo = ResultsRepository()

    results = ResultsFactory.create("Residuals")

    repo.add(results)

    assert repo.exists(results.id)


def test_get_results():
    repo = ResultsRepository()

    results = ResultsFactory.create("Residuals")

    repo.add(results)

    assert repo.get(results.id) == results


def test_list_results():
    repo = ResultsRepository()

    repo.add(ResultsFactory.create("Residuals"))
    repo.add(ResultsFactory.create("Forces"))

    assert len(repo.get_all()) == 2


def test_remove_results():
    repo = ResultsRepository()

    results = ResultsFactory.create("Residuals")

    repo.add(results)

    repo.remove(results.id)

    assert not repo.exists(results.id)


def test_clear_results():
    repo = ResultsRepository()

    repo.add(ResultsFactory.create("Residuals"))
    repo.add(ResultsFactory.create("Forces"))

    repo.clear()

    assert repo.get_all() == []