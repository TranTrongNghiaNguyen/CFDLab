"""
NASA airfoil provider.
"""

from pathlib import Path

from .filesystem import FileSystemProvider


class NASAProvider(
    FileSystemProvider,
):
    """
    Provider for NASA airfoil datasets.
    """

    @property
    def name(self) -> str:
        return "nasa"

    def __init__(
        self,
        root: str | Path,
    ):
        super().__init__(
            root,
        )