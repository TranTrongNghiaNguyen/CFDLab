"""
Airfoil database.
"""

from __future__ import annotations

from cfdlab.airfoil.metadata import (
    AirfoilRecord,
)


class AirfoilDatabase:
    """
    In-memory airfoil database.
    """

    def __init__(
        self,
    ) -> None:
        """
        Initialize an empty database.
        """

        self._records: dict[
            str,
            AirfoilRecord,
        ] = {}

    def count(
        self,
    ) -> int:
        """
        Return number of airfoils.
        """

        return len(
            self,
        )

    def clear(
        self,
    ) -> None:
        """
        Remove all airfoils.
        """

        self._records.clear()

    def list(
        self,
    ) -> list[str]:
        """
        Return sorted airfoil names.
        """

        return sorted(
            self._records.keys(),
        )

    def exists(
        self,
        name: str,
    ) -> bool:
        """
        Check whether an airfoil exists.
        """

        return (
            name.strip().lower()
            in self._records
        )

    def get(
        self,
        name: str,
    ) -> AirfoilRecord:
        """
        Return an airfoil record.
        """

        return self._records[
            name.strip().lower()
        ]
    
    def add(
        self,
        record: AirfoilRecord,
        *,
        overwrite: bool = False,
    ) -> None:
        """
        Add an airfoil record.
        """

        key = (
            record.name
            .strip()
            .lower()
        )

        if (
            not overwrite
            and key in self._records
        ):
            raise ValueError(
                f"Airfoil '{record.name}' already exists.",
            )

        self._records[
            key
        ] = record

    def remove(
        self,
        name: str,
    ) -> AirfoilRecord:
        """
        Remove an airfoil record.
        """

        key = (
            name.strip()
            .lower()
        )

        return self._records.pop(
            key,
        )

    def __len__(
        self,
    ) -> int:
        """
        Return number of airfoils.
        """

        return len(
            self._records,
        )