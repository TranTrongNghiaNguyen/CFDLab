"""Tests for results model."""

from cfdlab.results.model import CFDResults


def test_results_has_uuid():
    results = CFDResults(name="Residuals")

    assert isinstance(results.id, str)
    assert results.id


def test_results_name():
    results = CFDResults(name="Residuals")

    assert results.name == "Residuals"