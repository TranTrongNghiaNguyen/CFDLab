"""
Airfoil analysis utilities.
"""

from __future__ import annotations


import numpy as np

from .analyzer import GeometryAnalyzer


class AirfoilAnalyzer:
    """
    Airfoil-specific analysis algorithms.
    """

    @staticmethod
    def chord(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> float:
        """
        Compute the airfoil chord length.
        """

        GeometryAnalyzer._check_coords(
            upper,
        )

        GeometryAnalyzer._check_coords(
            lower,
        )

        le = 0.5 * (upper[0] + lower[0])

        te = 0.5 * (upper[-1] + lower[-1])

        return float(np.linalg.norm(te - le))

    @staticmethod
    def maximum_thickness(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> float:
        """
        Compute the maximum thickness.
        """

        _, thickness = AirfoilAnalyzer.thickness_distribution(
            upper,
            lower,
        )

        return float(np.max(thickness))

    @staticmethod
    def thickness_ratio(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> float:
        """
        Return thickness-to-chord ratio.
        """

        t = AirfoilAnalyzer.maximum_thickness(
            upper,
            lower,
        )

        c = AirfoilAnalyzer.chord(
            upper,
            lower,
        )

        return float(t / c)

    @staticmethod
    def maximum_thickness_location(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> tuple[float, float]:
        """
        Return the location of the maximum thickness.

        Returns
        -------
        tuple
            (x, thickness)
        """

        x, thickness = AirfoilAnalyzer.thickness_distribution(
            upper,
            lower,
        )

        idx = int(np.argmax(thickness))

        return (
            float(x[idx]),
            float(thickness[idx]),
        )

    @staticmethod
    def minimum_thickness(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> float:
        """
        Compute the minimum thickness.
        """

        _, thickness = AirfoilAnalyzer.thickness_distribution(
            upper,
            lower,
        )

        return float(np.min(thickness))

    @staticmethod
    def thickness_distribution(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Return the thickness distribution.

        Returns
        -------
        tuple
            (x, thickness)
        """

        n = min(
            len(upper),
            len(lower),
        )

        x = 0.5 * (upper[:n, 0] + lower[:n, 0])

        thickness = upper[:n, 1] - lower[:n, 1]

        return (
            x.copy(),
            thickness.copy(),
        )

    @staticmethod
    def relative_thickness(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> float:
        """
        Return the relative thickness (t/c).
        """

        t = AirfoilAnalyzer.maximum_thickness(
            upper,
            lower,
        )

        c = AirfoilAnalyzer.chord(
            upper,
            lower,
        )

        return float(t / c)

    @staticmethod
    def maximum_camber(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> float:
        """
        Compute the maximum camber.
        """

        _, camber = AirfoilAnalyzer.camber_distribution(
            upper,
            lower,
        )

        return float(np.max(camber))

    @staticmethod
    def minimum_camber(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> float:
        """
        Compute the minimum camber.
        """

        _, camber = AirfoilAnalyzer.camber_distribution(
            upper,
            lower,
        )

        return float(np.min(camber))

    @staticmethod
    def maximum_camber_location(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> tuple[float, float]:
        """
        Return the location of the maximum camber.

        Returns
        -------
        tuple
            (x, camber)
        """

        x, camber = AirfoilAnalyzer.camber_distribution(
            upper,
            lower,
        )

        idx = int(np.argmax(camber))

        return (
            float(x[idx]),
            float(camber[idx]),
        )

    @staticmethod
    def camber_distribution(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Return the camber distribution.

        Returns
        -------
        tuple
            (x, camber)
        """

        n = min(
            len(upper),
            len(lower),
        )

        x = 0.5 * (upper[:n, 0] + lower[:n, 0])

        camber = (upper[:n, 1] + lower[:n, 1]) * 0.5

        return (
            x.copy(),
            camber.copy(),
        )
