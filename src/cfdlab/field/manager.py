"""Field manager."""

from __future__ import annotations

from cfdlab.field.factory import FieldFactory
from cfdlab.field.model import FieldModel
from cfdlab.field.repository import FieldRepository


class FieldManager:
    """Field manager."""

    def __init__(self) -> None:
        """Initialize manager."""
        self._repository = FieldRepository()

    def create_field(self) -> FieldModel:
        """Create and store a field."""
        field = FieldFactory.create()
        self._repository.add(field)
        return field

    def get_field(self, field_id: str) -> FieldModel | None:
        """Get a field."""
        return self._repository.get(field_id)

    def list_fields(self) -> list[FieldModel]:
        """List all fields."""
        return self._repository.get_all()

    def delete_field(self, field_id: str) -> None:
        """Delete a field."""
        self._repository.remove(field_id)

    def clear_fields(self) -> None:
        """Clear all fields."""
        self._repository.clear()