"""Boundary factory."""

from __future__ import annotations

from cfdlab.boundary.model import BoundaryModel


class BoundaryFactory:
    """Boundary factory."""

    @staticmethod
    def create() -> BoundaryModel:
        """Create a boundary."""

        return BoundaryModel()