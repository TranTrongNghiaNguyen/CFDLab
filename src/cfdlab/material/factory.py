"""Material factory."""

from __future__ import annotations

from cfdlab.material.model import MaterialModel


class MaterialFactory:
    """Material factory."""

    @staticmethod
    def create() -> MaterialModel:
        """Create a material."""

        return MaterialModel()