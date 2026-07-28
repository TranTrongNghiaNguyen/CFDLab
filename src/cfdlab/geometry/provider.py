"""Geometry provider abstraction."""

from __future__ import annotations

from abc import ABC, abstractmethod


class GeometryProvider(ABC):
    """Abstract geometry provider."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name."""

    @abstractmethod
    def load(
        self,
        geometry,
    ):
        """
        Prepare geometry for downstream services.
        """

    @abstractmethod
    def validate(
        self,
        geometry,
    ) -> bool:
        """
        Validate a geometry.
        """