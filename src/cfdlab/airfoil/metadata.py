"""
Metadata for airfoil records.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from cfdlab.geometry.airfoil import (
    Airfoil,
)
from cfdlab.geometry.io import (
    AirfoilIO,
)

@dataclass(slots=True)
class AirfoilRecord:
    """
    Metadata describing an airfoil.
    """

    name: str

    filename: Path

    family: str | None = None

    source: str | None = None

    metadata: dict[str, object] = field(
        default_factory=dict,
    )

    def load(
        self,
    ) -> Airfoil:
        """
        Load the airfoil geometry.
        """

        (
            name,
            upper_x,
            upper_y,
            lower_x,
            lower_y,
        ) = AirfoilIO.read_dat(
            self.filename,
        )

        return Airfoil(
            upper_x,
            upper_y,
            lower_x,
            lower_y,
            name=name,
        )