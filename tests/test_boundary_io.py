"""Tests for boundary IO."""


def test_import_boundary_io() -> None:
    """BoundaryIO should be importable."""

    from cfdlab.boundary.io import BoundaryIO

    assert BoundaryIO is not None