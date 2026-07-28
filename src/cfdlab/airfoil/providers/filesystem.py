"""
Base provider for filesystem-based airfoil datasets.
"""

from __future__ import annotations

from pathlib import Path

from cfdlab.airfoil.metadata import AirfoilRecord

from .provider import DatasetProvider

from cfdlab.airfoil.normalize import (
    normalize_airfoil_name,
)


class FileSystemProvider(DatasetProvider):
    """
    Base class for providers backed by a directory of DAT files.
    """

    def __init__(
        self,
        root: str | Path,
    ):
        self.root = Path(root)

    def list(
        self,
    ) -> list[Path]:
        return sorted(
            path
            for path in self.root.iterdir()
            if (
                path.is_file()
                and path.suffix.lower() == ".dat"
            )
        )

    def count(
        self,
    ) -> int:
        return len(
            self.list(),
        )

    def get(
        self,
        name: str,
    ) -> Path | None:
        target = normalize_airfoil_name(name)

        for filename in self.list():
            if (
                normalize_airfoil_name(filename.name)
                == target
            ):
                return filename

        return None

    def exists(
        self,
        name: str,
    ) -> bool:
        return self.get(name) is not None

    def load_record(
        self,
        name: str,
    ) -> AirfoilRecord | None:
        filename = self.get(name)

        if filename is None:
            return None

        return AirfoilRecord(
                   name=normalize_airfoil_name(
                   filename.name,
                   ),
                   filename=filename,
               )