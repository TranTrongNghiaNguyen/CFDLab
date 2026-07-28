"""Tests for boundary factory."""

from cfdlab.boundary.factory import BoundaryFactory
from cfdlab.boundary.model import BoundaryModel

def test_import_boundary_factory() -> None:
    """BoundaryFactory should be importable."""

    from cfdlab.boundary.factory import BoundaryFactory

    assert BoundaryFactory is not None


def test_create_boundary_returns_boundary_model() -> None:
    """Factory should create a BoundaryModel."""

    boundary = BoundaryFactory.create()

    assert isinstance(boundary, BoundaryModel)