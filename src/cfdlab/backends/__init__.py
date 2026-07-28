"""
Solver backend abstractions.
"""

from .backend import Backend
from .descriptor import BackendDescriptor
from .registry import BackendRegistry

__all__ = [
    "Backend",
    "BackendDescriptor",
    "BackendRegistry",
]