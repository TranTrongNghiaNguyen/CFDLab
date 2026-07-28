"""
SU2 simulation results.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


class SU2Results:
    """
    Read SU2 output files.
    """

    def __init__(self, case_directory: str | Path):

        self.case_directory = Path(case_directory)

        self.history_file = self.case_directory / "history.csv"

        self.data = None

    def read(self):
        """
        Read history.csv.
        """

        if not self.history_file.exists():
            raise FileNotFoundError(self.history_file)

        self.data = pd.read_csv(self.history_file)
        self.data.columns = [c.strip().replace('"', "") for c in self.data.columns]

    @property
    def columns(self):
        """
        Return cleaned column names.
        """

        if self.data is None:
            self.read()

        return list(self.data.columns)

    def __getitem__(self, key):
        """
        Access one column.
        """

        if self.data is None:
            self.read()

        return self.data[key]

    def last(self, column):
        """
        Return the last value of a column.
        """

        if self.data is None:
            self.read()

        return self.data[column].iloc[-1]

    def head(self, n=5):
        """
        Return first rows.
        """

        if self.data is None:
            self.read()

        return self.data.head(n)

    def tail(self, n=5):
        """
        Return last rows.
        """

        if self.data is None:
            self.read()

        return self.data.tail(n)

    def dataframe(self):
        """
        Return the history DataFrame.
        """

        if self.data is None:
            self.read()

        return self.data

    def __repr__(self):

        return f"SU2Results('{self.case_directory}')"

    def has_column(self, column: str) -> bool:
        """
        Return True if the specified column exists.
        """

        if self.data is None:
            self.read()

        return column in self.data.columns

    def get(self, column: str, default=None):
        """
        Return a column if it exists, otherwise return default.
        """

        if self.data is None:
            self.read()

        if column not in self.data.columns:
            return default

        return self.data[column]

    @property
    def iterations(self):
        """
        Return the iteration column.
        """

        if self.data is None:
            self.read()

        candidates = (
            "Iteration",
            "ITER",
            "Inner_Iter",
        )

        for column in candidates:
            if column in self.data.columns:
                return self.data[column]

        return None

    @property
    def coefficients(self):
        """
        Return available aerodynamic coefficients.
        """

        if self.data is None:
            self.read()

        names = (
            "CL",
            "CD",
            "CSF",
            "CMx",
            "CMy",
            "CMz",
        )

        result = {}

        for name in names:
            if name in self.data.columns:
                result[name] = self.data[name]

        return result

    @property
    def final_coefficients(self):
        """
        Return the final aerodynamic coefficients.
        """

        return {
            name: values.iloc[-1]
            for name, values in self.coefficients.items()
        }

    @property
    def residuals(self):
        """
        Return residual columns.
        """

        if self.data is None:
            self.read()

        result = {}

        for column in self.data.columns:

            upper = column.upper()

            if (
                "RMS" in upper
                or "RESIDUAL" in upper
                or "RES_" in upper
            ):
                result[column] = self.data[column]

        return result