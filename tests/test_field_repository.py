"""Tests for field repository."""

from cfdlab.field.model import FieldModel
from cfdlab.field.repository import FieldRepository

def test_import_field_repository() -> None:
    """FieldRepository should be importable."""

    from cfdlab.field.repository import FieldRepository

    assert FieldRepository is not None


def test_add_field() -> None:
    repository = FieldRepository()

    field = FieldModel()

    repository.add(field)

    assert repository.exists(field.id)


def test_get_field() -> None:
    repository = FieldRepository()

    field = FieldModel()

    repository.add(field)

    assert repository.get(field.id) is field


def test_get_all_fields() -> None:
    repository = FieldRepository()

    repository.add(FieldModel())
    repository.add(FieldModel())

    assert len(repository.get_all()) == 2


def test_remove_field() -> None:
    repository = FieldRepository()

    field = FieldModel()

    repository.add(field)

    repository.remove(field.id)

    assert not repository.exists(field.id)


def test_clear_repository() -> None:
    repository = FieldRepository()

    repository.add(FieldModel())
    repository.add(FieldModel())

    repository.clear()

    assert repository.get_all() == []