"""
Airfoil repository.
"""

from __future__ import annotations

from pathlib import Path

from cfdlab.airfoil.database import (
    AirfoilDatabase,
)
from cfdlab.airfoil.metadata import (
    AirfoilRecord,
)


class AirfoilRepository:
    """
    Load airfoils from directories.
    """

    def __init__(
        self,
    ) -> None:
        """
        Initialize repository.
        """

        self.database = AirfoilDatabase()

    def load_directory(
        self,
        directory: str | Path,
        *,
        overwrite: bool = False,
    ) -> int:
        """
        Load all DAT files from a directory.

        Returns
        -------
        int
            Number of loaded airfoils.
        """

        directory = Path(
            directory,
        )

        count = 0

        for file in sorted(
            directory.glob(
                "*.dat",
            )
        ):

            record = AirfoilRecord(
                name=file.stem,
                filename=file,
            )

            self.database.add(
                record,
                overwrite=overwrite,
            )

            count += 1

        return count
    
    def load_file(
        self,
        filename: str | Path,
        *,
        overwrite: bool = False,
    ) -> None:
        """
        Load a single DAT file.
        """

        filename = Path(
            filename,
        )

        record = AirfoilRecord(
            name=filename.stem,
            filename=filename,
        )

        self.database.add(
            record,
            overwrite=overwrite,
        )
    
    def count(
        self,
    ) -> int:
        """
        Return number of airfoils.
        """

        return self.database.count()

    def list(
        self,
    ) -> list[str]:
        """
        Return airfoil names.
        """

        return self.database.list()

    def exists(
        self,
        name: str,
    ) -> bool:
        """
        Check whether an airfoil exists.
        """

        return self.database.exists(
            name,
        )

    def get(
        self,
        name: str,
    ) -> AirfoilRecord:
        """
        Return an airfoil record.
        """

        return self.database.get(
            name,
        )

    def clear(
        self,
    ) -> None:
        """
        Remove all airfoils.
        """

        self.database.clear()

