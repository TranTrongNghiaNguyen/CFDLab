"""Tests for material repository."""

from cfdlab.material.model import MaterialModel
from cfdlab.material.repository import MaterialRepository


def test_import_material_repository() -> None:
    """MaterialRepository should be importable."""

    from cfdlab.material.repository import MaterialRepository

    assert MaterialRepository is not None


def test_add_material() -> None:
    repository = MaterialRepository()

    material = MaterialModel()

    repository.add(material)

    assert repository.exists(material.id)


def test_get_material() -> None:
    repository = MaterialRepository()

    material = MaterialModel()

    repository.add(material)

    assert repository.get(material.id) is material


def test_get_all_materials() -> None:
    repository = MaterialRepository()

    repository.add(MaterialModel())
    repository.add(MaterialModel())

    assert len(repository.get_all()) == 2


def test_remove_material() -> None:
    repository = MaterialRepository()

    material = MaterialModel()

    repository.add(material)

    repository.remove(material.id)

    assert not repository.exists(material.id)


def test_clear_repository() -> None:
    repository = MaterialRepository()

    repository.add(MaterialModel())
    repository.add(MaterialModel())

    repository.clear()

    assert repository.get_all() == []