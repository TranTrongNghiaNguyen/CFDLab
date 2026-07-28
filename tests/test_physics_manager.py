"""Tests for physics manager."""

from cfdlab.physics.manager import PhysicsManager

def test_import_physics_manager() -> None:
    """PhysicsManager should be importable."""

    from cfdlab.physics.manager import PhysicsManager

    assert PhysicsManager is not None


def test_create_physics() -> None:
    manager = PhysicsManager()

    physics = manager.create_physics()

    assert physics is not None


def test_get_physics() -> None:
    manager = PhysicsManager()

    physics = manager.create_physics()

    assert manager.get_physics(physics.id) is physics


def test_list_physics() -> None:
    manager = PhysicsManager()

    manager.create_physics()
    manager.create_physics()

    assert len(manager.list_physics()) == 2


def test_delete_physics() -> None:
    manager = PhysicsManager()

    physics = manager.create_physics()

    manager.delete_physics(physics.id)

    assert manager.get_physics(physics.id) is None


def test_clear_physics() -> None:
    manager = PhysicsManager()

    manager.create_physics()
    manager.create_physics()

    manager.clear_physics()

    assert manager.list_physics() == []