"""Tests for material IO."""


def test_import_material_io() -> None:
    """MaterialIO should be importable."""

    from cfdlab.material.io import MaterialIO

    assert MaterialIO is not None