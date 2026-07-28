"""
Geometry primitive base class.
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod

from .model import GeometryModel


class Primitive(GeometryModel, ABC):
    """
    Base class for all geometry primitives.
    """

    @property
    @abstractmethod
    def primitive_type(self) -> str:
        """
        Primitive type.
        """