"""Tests for results factory."""

from cfdlab.results.factory import ResultsFactory


def test_factory_create_results():
    results = ResultsFactory.create("Residuals")

    assert results.name == "Residuals"