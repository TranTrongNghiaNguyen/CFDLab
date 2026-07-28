# src/cfdlab/solver/capability.py
"""Capabilities supported by solver providers."""

from enum import Enum, auto


class SolverCapability(Enum):
    """Capabilities that may be implemented by a solver provider."""

    SOLVE = auto()