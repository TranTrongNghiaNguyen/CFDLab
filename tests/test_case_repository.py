"""Tests for case repository."""

from cfdlab.case.factory import CaseFactory
from cfdlab.case.repository import CaseRepository


def test_add_case():
    """Repository should add a case."""

    repo = CaseRepository()

    case = CaseFactory.create("OpenFOAM Case")

    repo.add(case)

    assert repo.exists(case.id)


def test_get_case():
    """Repository should return a case."""

    repo = CaseRepository()

    case = CaseFactory.create("OpenFOAM Case")

    repo.add(case)

    assert repo.get(case.id) == case


def test_list_cases():
    """Repository should list all cases."""

    repo = CaseRepository()

    case1 = CaseFactory.create("Case 1")
    case2 = CaseFactory.create("Case 2")

    repo.add(case1)
    repo.add(case2)

    assert len(repo.get_all()) == 2


def test_remove_case():
    """Repository should remove a case."""

    repo = CaseRepository()

    case = CaseFactory.create("OpenFOAM Case")

    repo.add(case)

    repo.remove(case.id)

    assert not repo.exists(case.id)


def test_clear_cases():
    """Repository should clear all cases."""

    repo = CaseRepository()

    repo.add(CaseFactory.create("Case 1"))
    repo.add(CaseFactory.create("Case 2"))

    repo.clear()

    assert repo.get_all() == []