"""Boundary manager."""

from __future__ import annotations

from cfdlab.boundary.factory import BoundaryFactory
from cfdlab.boundary.model import BoundaryModel
from cfdlab.boundary.repository import BoundaryRepository


class BoundaryManager:
    """Boundary manager."""

    def __init__(self) -> None:
        """Initialize the boundary manager."""
        self._repository = BoundaryRepository()

    def create_boundary(self) -> BoundaryModel:
        """Create and store a boundary."""
        boundary = BoundaryFactory.create()
        self._repository.add(boundary)
        return boundary

    def get_boundary(self, boundary_id: str) -> BoundaryModel | None:
        """Get a boundary by ID."""
        return self._repository.get(boundary_id)

    def list_boundaries(self) -> list[BoundaryModel]:
        """List all boundaries."""
        return self._repository.get_all()

    def delete_boundary(self, boundary_id: str) -> None:
        """Delete a boundary by ID."""
        self._repository.remove(boundary_id)

    def clear_boundaries(self) -> None:
        """Clear all boundaries."""
        self._repository.clear()