"""
Backend detection utilities.
"""

from __future__ import annotations

from .dependency import Dependency
from .executable import Executable


class Backend:
    """
    Unified backend detection.
    """

    @staticmethod
    def python(module: str) -> bool:
        return Dependency.installed(module)

    @staticmethod
    def executable(name: str) -> bool:
        return Executable.exists(name)