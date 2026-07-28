"""Field factory."""

from __future__ import annotations

from cfdlab.field.model import FieldModel


class FieldFactory:
    """Field factory."""

    @staticmethod
    def create() -> FieldModel:
        """Create a field."""

        return FieldModel()