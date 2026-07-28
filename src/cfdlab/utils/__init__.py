"""
Utility functions used throughout CFDLab.
"""

from .logger import get_logger
from .paths import (DATA_DIR, DOCS_DIR, EXAMPLES_DIR, NOTEBOOKS_DIR,
                    PROJECT_ROOT, SRC_DIR)
from .shell import run_command
from .timer import Timer

__all__ = [
    "get_logger",
    "Timer",
    "run_command",
    "PROJECT_ROOT",
    "DATA_DIR",
    "DOCS_DIR",
    "EXAMPLES_DIR",
    "NOTEBOOKS_DIR",
    "SRC_DIR",
]
