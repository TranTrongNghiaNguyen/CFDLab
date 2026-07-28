"""Tests for field model."""

from uuid import UUID

from cfdlab.field.model import FieldModel

def test_import_field_model() -> None:
    """FieldModel should be importable."""

    from cfdlab.field.model import FieldModel

    assert FieldModel is not None


def test_field_model_has_unique_id() -> None:
    """FieldModel should have a unique UUID."""

    field = FieldModel()

    assert isinstance(UUID(field.id), UUID)