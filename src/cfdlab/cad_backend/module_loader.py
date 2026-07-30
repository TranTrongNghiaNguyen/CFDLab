# src/cfdlab/cad_backend/module_loader.py

from __future__ import annotations

import importlib
from types import ModuleType


class ModuleLoader:
    """
    Dynamically load a CAD application's Python module.
    """

    @staticmethod
    def load(
        module_name: str,
    ) -> ModuleType:
        return importlib.import_module(
            module_name,
        )