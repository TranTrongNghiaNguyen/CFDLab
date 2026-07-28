# src/cfdlab/system/executable_locator.py

from __future__ import annotations

import shutil
from pathlib import Path

from .executable import Executable


class ExecutableNotFound(RuntimeError):
    """Raised when an executable cannot be located."""


class ExecutableLocator:

    def find(
        self,
        command: str,
    ) -> Executable:

        location = shutil.which(command)

        if location is None:
            raise ExecutableNotFound(
                f"Executable '{command}' was not found."
            )

        return Executable(
            name=command,
            command=command,
            path=Path(location),
        )