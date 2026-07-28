"""Material manager."""

from __future__ import annotations

from cfdlab.material.factory import MaterialFactory
from cfdlab.material.model import MaterialModel
from cfdlab.material.repository import MaterialRepository


class MaterialManager:
    """Material manager."""

    def __init__(self) -> None:
        self._repository = MaterialRepository()

    def create_material(self) -> MaterialModel:
        """Create and store a material."""

        material = MaterialFactory.create()
        self._repository.add(material)
        return material

    def get_material(self, material_id: str) -> MaterialModel | None:
        """Get a material."""

        return self._repository.get(material_id)

    def list_materials(self) -> list[MaterialModel]:
        """List all materials."""

        return self._repository.get_all()

    def delete_material(self, material_id: str) -> None:
        """Delete a material."""

        self._repository.remove(material_id)

    def clear_materials(self) -> None:
        """Clear all materials."""

        self._repository.clear()