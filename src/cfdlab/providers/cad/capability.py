# src/cfdlab/providers/cad/capability.py

"""
CAD provider capabilities.
"""

from __future__ import annotations

from enum import StrEnum


class CADCapability(StrEnum):
    """
    Common capabilities supported by CAD providers.
    """

    CREATE = "create"

    IMPORT = "import"

    EXPORT = "export"

    BOOLEAN = "boolean"

    TRANSFORM = "transform"

    FILLET = "fillet"

    CHAMFER = "chamfer"

    LOFT = "loft"

    SWEEP = "sweep"