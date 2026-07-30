# src/cfdlab/cad_backend/build123d/session.py

from __future__ import annotations

from types import ModuleType
from typing import Any

from cfdlab.cad_backend.module_loader import ModuleLoader
from cfdlab.cad_backend.session import CADSession


class Build123dSession(CADSession):
    """
    Session for interacting with the Build123d API.

    CFDLab forwards API calls directly to Build123d without
    wrapping or reimplementing CAD functionality.
    """

    def __init__(self) -> None:
        super().__init__()

        self._loader = ModuleLoader()
        self._module: ModuleType | None = None

    def connect(self) -> None:
        """
        Load the Build123d module.
        """
        self._module = self._loader.load("build123d")

    def disconnect(self) -> None:
        """
        Release the loaded module.
        """
        self._module = None

    @property
    def root(self) -> Any:
        """
        Root object exposed by Build123d.
        """
        if self._module is None:
            raise RuntimeError(
                "Build123dSession is not connected."
            )

        return self._module