# src/cfdlab/cad_backend/nx/backend.py

from __future__ import annotations

from cfdlab.cad_backend.backend import CADBackend
from cfdlab.cad_backend.registry import CADBackendRegistry

from .session import NXSession


class NXBackend(CADBackend):
    """
    Siemens NX backend.
    """

    @property
    def name(self) -> str:
        return "nx"

    def create_session(self) -> NXSession:

        session = NXSession()
        session.connect()

        return session


CADBackendRegistry.register(
    NXBackend(),
)