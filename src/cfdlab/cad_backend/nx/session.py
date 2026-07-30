# src/cfdlab/cad_backend/nx/session.py

from __future__ import annotations

from typing import Any

from cfdlab.cad_backend.module_loader import ModuleLoader
from cfdlab.cad_backend.session import CADSession


class NXSession(CADSession):
    """
    Siemens NX session.
    """

    def __init__(self) -> None:
        super().__init__()

        self._nxopen = None
        self._session = None
        self._work_part = None

    def connect(self) -> None:
        """
        Connect to the current Siemens NX session.
        """

        self._nxopen = ModuleLoader.load(
            "NXOpen",
        )

        self._session = self._nxopen.Session.GetSession()

        self._work_part = self._session.Parts.Work

    def disconnect(self) -> None:
        """
        Release references.

        Siemens NX manages the application lifetime.
        """

        self._work_part = None
        self._session = None
        self._nxopen = None

    @property
    def root(self) -> Any:
        """
        Active work part.
        """

        return self._work_part