"""Tests for field provider."""


def test_import_field_provider() -> None:
    """FieldProvider should be importable."""

    from cfdlab.field.provider import FieldProvider

    assert FieldProvider is not None