"""Tests for results manager."""

from cfdlab.results.manager import ResultsManager


def test_create_results():
    manager = ResultsManager()

    results = manager.create_results("Residuals")

    assert results.name == "Residuals"


def test_get_results():
    manager = ResultsManager()

    results = manager.create_results("Residuals")

    assert manager.get_results(results.id) == results


def test_list_results():
    manager = ResultsManager()

    manager.create_results("Residuals")
    manager.create_results("Forces")

    assert len(manager.list_results()) == 2


def test_delete_results():
    manager = ResultsManager()

    results = manager.create_results("Residuals")

    manager.delete_results(results.id)

    assert manager.get_results(results.id) is None


def test_clear_results():
    manager = ResultsManager()

    manager.create_results("Residuals")
    manager.create_results("Forces")

    manager.clear_results()

    assert manager.list_results() == []