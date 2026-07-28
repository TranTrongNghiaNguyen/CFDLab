"""Tests for field factory."""

from cfdlab.field.factory import FieldFactory
from cfdlab.field.model import FieldModel

def test_import_field_factory() -> None:
    """FieldFactory should be importable."""

    from cfdlab.field.factory import FieldFactory

    assert FieldFactory is not None


def test_create_field_returns_field_model() -> None:
    """Factory should create a FieldModel."""

    field = FieldFactory.create()

    assert isinstance(field, FieldModel)