"""Tests for boundary repository."""

from cfdlab.boundary.model import BoundaryModel
from cfdlab.boundary.repository import BoundaryRepository

def test_import_boundary_repository() -> None:
    """BoundaryRepository should be importable."""

    from cfdlab.boundary.repository import BoundaryRepository

    assert BoundaryRepository is not None


def test_add_boundary() -> None:
    repository = BoundaryRepository()

    boundary = BoundaryModel()

    repository.add(boundary)

    assert repository.exists(boundary.id)


def test_get_boundary() -> None:
    repository = BoundaryRepository()

    boundary = BoundaryModel()

    repository.add(boundary)

    assert repository.get(boundary.id) is boundary


def test_get_all_boundaries() -> None:
    repository = BoundaryRepository()

    repository.add(BoundaryModel())
    repository.add(BoundaryModel())

    assert len(repository.get_all()) == 2


def test_remove_boundary() -> None:
    repository = BoundaryRepository()

    boundary = BoundaryModel()

    repository.add(boundary)

    repository.remove(boundary.id)

    assert not repository.exists(boundary.id)


def test_clear_repository() -> None:
    repository = BoundaryRepository()

    repository.add(BoundaryModel())
    repository.add(BoundaryModel())

    repository.clear()

    assert repository.get_all() == []