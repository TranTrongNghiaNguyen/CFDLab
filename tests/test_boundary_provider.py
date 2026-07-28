"""Tests for boundary provider."""


def test_import_boundary_provider() -> None:
    """BoundaryProvider should be importable."""

    from cfdlab.boundary.provider import BoundaryProvider

    assert BoundaryProvider is not None