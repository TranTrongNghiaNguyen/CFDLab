"""
Dependency utilities.
"""

from __future__ import annotations

import importlib.util


class Dependency:

    @staticmethod
    def installed(module: str) -> bool:

        return importlib.util.find_spec(module) is not None