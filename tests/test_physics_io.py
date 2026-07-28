"""Tests for physics IO."""


def test_import_physics_io() -> None:
    """PhysicsIO should be importable."""

    from cfdlab.physics.io import PhysicsIO

    assert PhysicsIO is not None