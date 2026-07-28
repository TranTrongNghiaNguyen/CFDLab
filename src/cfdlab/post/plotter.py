"""
2D plotting utilities.
"""

from __future__ import annotations

import matplotlib.pyplot as plt


class Plotter:
    """
    Plot CFD results.
    """

    def plot(self, data, column: str):
        """
        Plot one column from a pandas DataFrame.
        """

        if column not in data.columns:
            raise ValueError(f"Unknown column: {column}")

        plt.figure(figsize=(8, 5))

        plt.plot(data[column])

        plt.title(f"Residual History: {column}")

        plt.xlabel("Iteration")

        plt.ylabel(column)

        plt.grid(True)

        plt.tight_layout()

        plt.show()
