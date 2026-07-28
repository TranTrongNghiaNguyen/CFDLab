"""
Airfoil search.
"""

from __future__ import annotations

from cfdlab.airfoil.database import (
    AirfoilDatabase,
)
from cfdlab.airfoil.metadata import (
    AirfoilRecord,
)


class AirfoilSearch:
    """
    Search airfoils in a database.
    """

    def __init__(
        self,
        database: AirfoilDatabase,
    ) -> None:
        """
        Initialize search engine.
        """

        self.database = database

    def search(
        self,
        keyword: str,
    ) -> list[AirfoilRecord]:
        """
        Search by airfoil name.
        """

        keyword = (
            keyword
            .strip()
            .lower()
        )

        matches: list[
            AirfoilRecord
        ] = []

        for name in self.database.list():

            if (
                keyword
                in name
            ):

                matches.append(
                    self.database.get(
                        name,
                    )
                )

        return matches
    
    def exact(
        self,
        name: str,
    ) -> list[AirfoilRecord]:
        """
        Search by exact airfoil name.
        """

        name = (
            name
            .strip()
            .lower()
        )

        if self.database.exists(
            name,
        ):
            return [
                self.database.get(
                    name,
                )
            ]

        return []


    def startswith(
        self,
        prefix: str,
    ) -> list[AirfoilRecord]:
        """
        Search by prefix.
        """

        prefix = (
            prefix
            .strip()
            .lower()
        )

        matches: list[
            AirfoilRecord
        ] = []

        for name in self.database.list():

            if name.startswith(
                prefix,
            ):

                matches.append(
                    self.database.get(
                        name,
                    )
                )

        return matches


    def endswith(
        self,
        suffix: str,
    ) -> list[AirfoilRecord]:
        """
        Search by suffix.
        """

        suffix = (
            suffix
            .strip()
            .lower()
        )

        matches: list[
            AirfoilRecord
        ] = []

        for name in self.database.list():

            if name.endswith(
                suffix,
            ):

                matches.append(
                    self.database.get(
                        name,
                    )
                )

        return matches