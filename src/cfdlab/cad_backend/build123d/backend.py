# src/cfdlab/cad_backend/build123d/backend.py

from __future__ import annotations

from build123d import Part

from cfdlab.cad_backend.backend import CADBackend
from cfdlab.cad_backend.registry import CADBackendRegistry

from .session import Build123dSession
from .translator import Build123dGeometryTranslator


class Build123dBackend(CADBackend):
    """
    Build123d backend.

    Responsibilities
    ----------------
    * Translate CFDLab geometry into Build123d objects.
    * Create Build123d automation sessions.
    """

    def __init__(self) -> None:
        self._translator = Build123dGeometryTranslator()

    @property
    def name(self) -> str:
        return "build123d"

    def create_session(self) -> Build123dSession:

        session = Build123dSession()

        session.connect()

        return session

    def build(
        self,
        geometry,
    ) -> Part:

        return self._translator.translate(
            geometry,
        )


CADBackendRegistry.register(
    Build123dBackend(),
)