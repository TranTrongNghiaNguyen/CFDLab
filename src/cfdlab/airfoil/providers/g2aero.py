"""
G2Aero airfoil provider.
"""

from __future__ import annotations

from pathlib import Path

from .filesystem import (
    FileSystemProvider,
)


class G2AeroProvider(
    FileSystemProvider,
):
    """
    Provider for local G2Aero datasets.
    """

    @property
    def name(self) -> str:
        return "g2aero"

    def __init__(
        self,
        root: str | Path,
    ):
        super().__init__(
            root,
        )