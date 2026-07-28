"""Tests for case factory."""

from cfdlab.case.factory import CaseFactory


def test_factory_create_case():
    """Factory should create a CFD case."""

    case = CaseFactory.create("OpenFOAM Case")

    assert case.name == "OpenFOAM Case"