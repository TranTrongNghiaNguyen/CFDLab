"""Tests for field manager."""

from cfdlab.field.manager import FieldManager

def test_import_field_manager() -> None:
    """FieldManager should be importable."""

    from cfdlab.field.manager import FieldManager

    assert FieldManager is not None


def test_create_field() -> None:
    manager = FieldManager()

    field = manager.create_field()

    assert field is not None


def test_get_field() -> None:
    manager = FieldManager()

    field = manager.create_field()

    assert manager.get_field(field.id) is field


def test_list_fields() -> None:
    manager = FieldManager()

    manager.create_field()
    manager.create_field()

    assert len(manager.list_fields()) == 2


def test_delete_field() -> None:
    manager = FieldManager()

    field = manager.create_field()

    manager.delete_field(field.id)

    assert manager.get_field(field.id) is None


def test_clear_fields() -> None:
    manager = FieldManager()

    manager.create_field()
    manager.create_field()

    manager.clear_fields()

    assert manager.list_fields() == []