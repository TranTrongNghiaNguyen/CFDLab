"""
Geometry plotting.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np


class GeometryPlotter:
    """
    Geometry plotting utilities.
    """

    def plot(
        self,
        upper_x: np.ndarray,
        upper_y: np.ndarray,
        lower_x: np.ndarray,
        lower_y: np.ndarray,
        title: str = "Airfoil",
    ):
        """
        Plot an airfoil geometry.

        Parameters
        ----------
        upper_x, upper_y
            Upper surface coordinates.

        lower_x, lower_y
            Lower surface coordinates.

        title : str
            Figure title.
        """

        plt.figure()

        plt.plot(
            upper_x,
            upper_y,
            label="Upper Surface",
        )

        plt.plot(
            lower_x,
            lower_y,
            label="Lower Surface",
        )

        plt.axis("equal")

        plt.grid(True)

        plt.xlabel("x")

        plt.ylabel("y")

        plt.title(title)

        plt.legend()

        plt.show()
