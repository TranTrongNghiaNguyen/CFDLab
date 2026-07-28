"""
Geometry translator interface.
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod

from .model import GeometryModel


class GeometryTranslator(ABC):
    """
    Geometry translator.
    """

    @abstractmethod
    def translate(
        self,
        geometry: GeometryModel,
    ):
        """
        Translate geometry into
        backend representation.
        """