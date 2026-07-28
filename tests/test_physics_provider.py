"""Tests for physics provider."""


def test_import_physics_provider() -> None:
    """PhysicsProvider should be importable."""

    from cfdlab.physics.provider import PhysicsProvider

    assert PhysicsProvider is not None