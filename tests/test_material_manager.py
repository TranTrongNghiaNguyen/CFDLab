"""Tests for material manager."""

from cfdlab.material.manager import MaterialManager


def test_import_material_manager() -> None:
    """MaterialManager should be importable."""

    from cfdlab.material.manager import MaterialManager

    assert MaterialManager is not None


def test_create_material() -> None:
    """Manager should create a material."""

    manager = MaterialManager()

    material = manager.create_material()

    assert material is not None


def test_get_material() -> None:
    """Manager should get a material by id."""

    manager = MaterialManager()

    material = manager.create_material()

    assert manager.get_material(material.id) is material


def test_list_materials() -> None:
    """Manager should list all materials."""

    manager = MaterialManager()

    manager.create_material()
    manager.create_material()

    assert len(manager.list_materials()) == 2


def test_delete_material() -> None:
    """Manager should delete a material."""

    manager = MaterialManager()

    material = manager.create_material()

    manager.delete_material(material.id)

    assert manager.get_material(material.id) is None


def test_clear_materials() -> None:
    """Manager should clear all materials."""

    manager = MaterialManager()

    manager.create_material()
    manager.create_material()

    manager.clear_materials()

    assert manager.list_materials() == []