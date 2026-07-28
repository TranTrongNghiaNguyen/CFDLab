"""Base interface for mesh generators."""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod


class Mesher(ABC):
    """Base interface for mesh generation."""

    @abstractmethod
    def generate(
        self,
        dimension: int,
        options: dict | None = None,
    ):
        """Generate a mesh from the current backend model."""
        raise NotImplementedError