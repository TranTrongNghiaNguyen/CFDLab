"""Tests for physics model."""

from uuid import UUID

from cfdlab.physics.model import PhysicsModel

def test_import_physics_model() -> None:
    """PhysicsModel should be importable."""

    from cfdlab.physics.model import PhysicsModel

    assert PhysicsModel is not None


def test_physics_model_has_unique_id() -> None:
    """PhysicsModel should have a unique UUID."""

    physics = PhysicsModel()

    assert isinstance(UUID(physics.id), UUID)