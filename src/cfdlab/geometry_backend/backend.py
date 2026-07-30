"""Geometry backend interface."""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod


class GeometryBackend(ABC):
    """Base class for geometry backends."""

    @abstractmethod
    def translate(
        self,
        geometry,
    ):
        """
        Translate a CFDLab geometry object into the
        backend-specific representation.
        """
        raise NotImplementedError