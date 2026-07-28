"""Tests for boundary model."""

from uuid import UUID

def test_import_boundary_model() -> None:
    """BoundaryModel should be importable."""

    from cfdlab.boundary.model import BoundaryModel

    assert BoundaryModel is not None


def test_boundary_model_has_unique_id() -> None:
    """BoundaryModel should have a unique UUID."""

    from cfdlab.boundary.model import BoundaryModel

    boundary = BoundaryModel()

    assert isinstance(UUID(boundary.id), UUID)