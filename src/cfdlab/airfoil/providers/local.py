"""
Local folder airfoil provider.
"""

from __future__ import annotations

from pathlib import Path

from .filesystem import FileSystemProvider


class LocalFolderProvider(FileSystemProvider):

    @property
    def name(self) -> str:
        return "local"

    def __init__(
        self,
        root: str | Path,
    ):
        super().__init__(root)