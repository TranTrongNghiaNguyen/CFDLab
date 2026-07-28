"""
Geometry input/output utilities.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np


class AirfoilIO:
    """
    Airfoil input/output utilities.
    """

    @staticmethod
    def write_dat(
        filename: str | Path,
        upper_x: np.ndarray,
        upper_y: np.ndarray,
        lower_x: np.ndarray,
        lower_y: np.ndarray,
        name: str = "Airfoil",
    ):
        """
        Write an airfoil DAT file.
        """

        filename = Path(filename)

        with filename.open(
            "w",
            encoding="utf-8",
        ) as f:

            f.write(f"{name}\n")

            # Upper surface (TE -> LE)
            for x, y in zip(
                upper_x[::-1],
                upper_y[::-1],
            ):
                f.write(f"{x:.16f} {y:.16f}\n")

            # Lower surface (LE -> TE)
            # Skip duplicated leading edge
            for x, y in zip(
                lower_x[1:],
                lower_y[1:],
            ):
                f.write(f"{x:.16f} {y:.16f}\n")

    @staticmethod
    def read_dat(
        filename: str | Path,
    ):
        """
        Read an airfoil DAT file.
        """

        filename = Path(filename)

        if not filename.exists():
            raise FileNotFoundError(filename)

        with filename.open(
            "r",
            encoding="utf-8",
        ) as f:

            lines = [line.strip() for line in f if line.strip()]

        name = lines[0]

        coords = np.loadtxt(lines[1:])

        # -------------------------------------------------
        # DAT format:
        #
        # TE (upper)
        # ...
        # LE
        # ...
        # TE (lower)
        #
        # Find the leading edge and split there.
        # -------------------------------------------------

        dx = np.diff(coords[:, 0])

        # Leading edge là nơi x đổi từ giảm sang tăng
        candidates = np.where(dx > 0)[0]

        if len(candidates) == 0:
            raise ValueError("Cannot locate leading edge.")

        le = int(candidates[0] + 1)

        upper = coords[: le + 1]
        lower = coords[le:]

        # Convert upper surface to LE -> TE
        upper = upper[::-1]

        upper_x = upper[:, 0]
        upper_y = upper[:, 1]

        lower_x = lower[:, 0]
        lower_y = lower[:, 1]

        print("\n========== READ_DAT DEBUG ==========")

        print("coords =")
        print(coords)

        print("dx =", dx)

        print("leading edge index =", le)

        print("upper_x =", upper_x)
        print("upper_y =", upper_y)

        print("lower_x =", lower_x)
        print("lower_y =", lower_y)

        print("===================================\n")

        return (
            name,
            upper_x,
            upper_y,
            lower_x,
            lower_y,
        )
