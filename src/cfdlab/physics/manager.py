"""Physics manager."""

from __future__ import annotations

from cfdlab.physics.factory import PhysicsFactory
from cfdlab.physics.model import PhysicsModel
from cfdlab.physics.repository import PhysicsRepository


class PhysicsManager:
    """Physics manager."""

    def __init__(self) -> None:
        """Initialize manager."""
        self._repository = PhysicsRepository()

    def create_physics(self) -> PhysicsModel:
        """Create and store physics."""
        physics = PhysicsFactory.create()
        self._repository.add(physics)
        return physics

    def get_physics(self, physics_id: str) -> PhysicsModel | None:
        """Get physics."""
        return self._repository.get(physics_id)

    def list_physics(self) -> list[PhysicsModel]:
        """List all physics."""
        return self._repository.get_all()

    def delete_physics(self, physics_id: str) -> None:
        """Delete physics."""
        self._repository.remove(physics_id)

    def clear_physics(self) -> None:
        """Clear all physics."""
        self._repository.clear()