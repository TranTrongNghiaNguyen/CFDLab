from abc import ABC, abstractmethod


class GeometryProvider(ABC):
    """Abstract base class for geometry providers."""

    @abstractmethod
    def load(self):
        """Return an iterable of GeometryModel."""
        raise NotImplementedError