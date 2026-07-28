"""
User airfoil provider.
"""

from pathlib import Path

from .filesystem import FileSystemProvider


class UserProvider(FileSystemProvider):
    """
    Provider for user airfoil datasets.
    """

    @property
    def name(self) -> str:
        return "user"

    def __init__(
        self,
        root: str | Path,
    ):
        super().__init__(root)