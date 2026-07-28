"""
AirfoilTools airfoil provider.
"""

from pathlib import Path

from .filesystem import FileSystemProvider


class AirfoilToolsProvider(
    FileSystemProvider,
):
    """
    Provider for AirfoilTools datasets.
    """

    @property
    def name(self) -> str:
        return "airfoiltools"

    def __init__(
        self,
        root: str | Path,
    ):
        super().__init__(
            root,
        )