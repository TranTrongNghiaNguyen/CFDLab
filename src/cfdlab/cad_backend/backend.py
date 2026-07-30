# src/cfdlab/cad_backend/backend.py

from __future__ import annotations

from abc import ABC, abstractmethod

from .session import CADSession


class CADBackend(ABC):
    """
    Abstract CAD backend.

    A backend knows how to create a session with a specific CAD
    application.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique backend name."""

    @abstractmethod
    def create_session(self) -> CADSession:
        """
        Create a new CAD session.
        """