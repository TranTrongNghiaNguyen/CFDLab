"""
UIUC airfoil provider.
"""

from __future__ import annotations

from pathlib import Path

from .filesystem import FileSystemProvider


class UIUCProvider(FileSystemProvider):

    @property
    def name(self) -> str:
        return "uiuc"

    def __init__(
        self,
        root: str | Path,
    ):
        super().__init__(root)