"""Tests for field IO."""


def test_import_field_io() -> None:
    """FieldIO should be importable."""

    from cfdlab.field.io import FieldIO

    assert FieldIO is not None