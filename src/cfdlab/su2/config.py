# src/cfdlab/su2/config.py

"""
SU2 configuration file.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


class SU2Config:
    """
    Representation of an SU2 configuration file.
    """

    def __init__(self, filename: str | Path):

        self.filename = Path(filename)

        self.parameters: dict[str, Any] = {}

    def __repr__(self):

        return f"SU2Config('{self.filename}')"

    # ------------------------------------------------------------------
    # Dictionary interface
    # ------------------------------------------------------------------

    def __getitem__(self, key: str):

        return self.parameters[key]

    def __setitem__(self, key: str, value: Any):

        self.parameters[key] = value

    def __contains__(self, key: str):

        return key in self.parameters

    def keys(self):

        return self.parameters.keys()

    def values(self):

        return self.parameters.values()

    def items(self):

        return self.parameters.items()

    def get(
        self,
        key: str,
        default: Any = None,
    ) -> Any:

        return self.parameters.get(key, default)

    def set(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.parameters[key] = value

    def update(
        self,
        values: dict[str, Any],
    ) -> None:

        self.parameters.update(values)

    # ------------------------------------------------------------------
    # Templates
    # ------------------------------------------------------------------

    def euler(self) -> None:

        self.update(
            {
                "SOLVER": "EULER",
                "MATH_PROBLEM": "DIRECT",
                "OUTPUT_FORMAT": "PARAVIEW",
            }
        )

    def navier_stokes(self) -> None:

        self.update(
            {
                "SOLVER": "NAVIER_STOKES",
                "MATH_PROBLEM": "DIRECT",
                "OUTPUT_FORMAT": "PARAVIEW",
            }
        )

    def rans(self) -> None:

        self.update(
            {
                "SOLVER": "RANS",
                "MATH_PROBLEM": "DIRECT",
                "OUTPUT_FORMAT": "PARAVIEW",
            }
        )

    # ------------------------------------------------------------------
    # IO
    # ------------------------------------------------------------------

    def _parse_value(
        self,
        value: str,
    ) -> Any:

        value = value.strip()

        if value.upper() == "YES":
            return True

        if value.upper() == "NO":
            return False

        try:
            return int(value)
        except ValueError:
            pass

        try:
            return float(value)
        except ValueError:
            pass

        return value

    def read(self) -> None:

        self.parameters.clear()

        if not self.filename.exists():
            raise FileNotFoundError(self.filename)

        with self.filename.open("r") as f:

            for line in f:

                line = line.strip()

                if not line:
                    continue

                if line.startswith("%"):
                    continue

                if "=" not in line:
                    continue

                key, value = line.split("=", 1)

                self.parameters[key.strip()] = self._parse_value(
                    value,
                )

    def validate(self) -> None:

        required = [
            "SOLVER",
            "MATH_PROBLEM",
        ]

        missing = [
            key
            for key in required
            if key not in self.parameters
        ]

        if missing:

            raise ValueError(
                "Missing required SU2 parameters: "
                + ", ".join(missing)
            )

    @staticmethod
    def _format_value(
        value: Any,
    ) -> str:

        if isinstance(value, bool):
            return "YES" if value else "NO"

        if isinstance(value, (list, tuple)):
            return "( " + ", ".join(map(str, value)) + " )"

        return str(value)

    def write(self) -> None:

        self.validate()

        self.filename.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with self.filename.open("w") as f:

            for key, value in self.parameters.items():

                f.write(
                    f"{key} = {self._format_value(value)}\n"
                )