"""Tests for case manager."""

from cfdlab.case.manager import CaseManager


def test_create_case():
    """Manager should create a CFD case."""

    manager = CaseManager()

    case = manager.create_case("OpenFOAM Case")

    assert case.name == "OpenFOAM Case"


def test_get_case():
    """Manager should return a CFD case."""

    manager = CaseManager()

    case = manager.create_case("OpenFOAM Case")

    assert manager.get_case(case.id) == case


def test_list_cases():
    """Manager should list CFD cases."""

    manager = CaseManager()

    manager.create_case("Case 1")
    manager.create_case("Case 2")

    assert len(manager.list_cases()) == 2


def test_delete_case():
    """Manager should delete a CFD case."""

    manager = CaseManager()

    case = manager.create_case("OpenFOAM Case")

    manager.delete_case(case.id)

    assert manager.get_case(case.id) is None


def test_clear_cases():
    """Manager should clear all CFD cases."""

    manager = CaseManager()

    manager.create_case("Case 1")
    manager.create_case("Case 2")

    manager.clear_cases()

    assert manager.list_cases() == []


from cfdlab.case.manager import CaseManager


def test_assign_geometry_to_case():
    manager = CaseManager()

    case = manager.create_case("Airfoil")

    manager.assign_geometry(
        case.id,
        "geometry-1",
    )

    assert manager.get_case(case.id).geometry_id == "geometry-1"