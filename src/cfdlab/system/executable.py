"""
Executable detection utilities.
"""

from __future__ import annotations

import shutil


class Executable:
    """
    Utility for detecting executables in PATH.
    """

    @staticmethod
    def exists(name: str) -> bool:
        return shutil.which(name) is not None