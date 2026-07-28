"""Tests for boundary manager."""

from cfdlab.boundary.manager import BoundaryManager

def test_import_boundary_manager() -> None:
    """BoundaryManager should be importable."""

    from cfdlab.boundary.manager import BoundaryManager

    assert BoundaryManager is not None


def test_create_boundary() -> None:
    manager = BoundaryManager()

    boundary = manager.create_boundary()

    assert boundary is not None


def test_get_boundary() -> None:
    manager = BoundaryManager()

    boundary = manager.create_boundary()

    assert manager.get_boundary(boundary.id) is boundary


def test_list_boundaries() -> None:
    manager = BoundaryManager()

    manager.create_boundary()
    manager.create_boundary()

    assert len(manager.list_boundaries()) == 2


def test_delete_boundary() -> None:
    manager = BoundaryManager()

    boundary = manager.create_boundary()

    manager.delete_boundary(boundary.id)

    assert manager.get_boundary(boundary.id) is None


def test_clear_boundaries() -> None:
    manager = BoundaryManager()

    manager.create_boundary()
    manager.create_boundary()

    manager.clear_boundaries()

    assert manager.list_boundaries() == []