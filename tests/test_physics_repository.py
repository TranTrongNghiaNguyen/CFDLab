"""Tests for physics repository."""

from cfdlab.physics.model import PhysicsModel
from cfdlab.physics.repository import PhysicsRepository

def test_import_physics_repository() -> None:
    """PhysicsRepository should be importable."""

    from cfdlab.physics.repository import PhysicsRepository

    assert PhysicsRepository is not None


def test_add_physics() -> None:
    repository = PhysicsRepository()

    physics = PhysicsModel()

    repository.add(physics)

    assert repository.exists(physics.id)


def test_get_physics() -> None:
    repository = PhysicsRepository()

    physics = PhysicsModel()

    repository.add(physics)

    assert repository.get(physics.id) is physics


def test_get_all_physics() -> None:
    repository = PhysicsRepository()

    repository.add(PhysicsModel())
    repository.add(PhysicsModel())

    assert len(repository.get_all()) == 2


def test_remove_physics() -> None:
    repository = PhysicsRepository()

    physics = PhysicsModel()

    repository.add(physics)

    repository.remove(physics.id)

    assert not repository.exists(physics.id)


def test_clear_repository() -> None:
    repository = PhysicsRepository()

    repository.add(PhysicsModel())
    repository.add(PhysicsModel())

    repository.clear()

    assert repository.get_all() == []