"""Physics factory."""

from __future__ import annotations

from cfdlab.physics.model import PhysicsModel


class PhysicsFactory:
    """Physics factory."""

    @staticmethod
    def create() -> PhysicsModel:
        """Create a physics configuration."""

        return PhysicsModel()