"""Tests for physics factory."""

from cfdlab.physics.factory import PhysicsFactory
from cfdlab.physics.model import PhysicsModel

def test_import_physics_factory() -> None:
    """PhysicsFactory should be importable."""

    from cfdlab.physics.factory import PhysicsFactory

    assert PhysicsFactory is not None


def test_create_physics_returns_physics_model() -> None:
    """Factory should create a PhysicsModel."""

    physics = PhysicsFactory.create()

    assert isinstance(physics, PhysicsModel)