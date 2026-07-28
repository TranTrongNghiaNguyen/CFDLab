"""
Geometry repair utilities.
"""

from __future__ import annotations

import numpy as np

from .analyzer import GeometryAnalyzer


class GeometryRepair:
    """
    Geometry repair algorithms.
    """

    @staticmethod
    def normalize(
        coords: np.ndarray,
    ) -> np.ndarray:
        """
        Normalize geometry coordinates.

        The leading edge is translated to x = 0,
        and the geometry is scaled so that the
        chord length becomes 1.

        Parameters
        ----------
        coords : numpy.ndarray
            Coordinate array.

        Returns
        -------
        numpy.ndarray
            Normalized coordinates.
        """

        GeometryAnalyzer._check_coords(coords)

        coords = coords.copy()

        xmin = np.min(coords[:, 0])

        xmax = np.max(coords[:, 0])

        chord = xmax - xmin

        if chord <= 0.0:
            raise ValueError("Invalid chord length.")

        coords[:, 0] -= xmin

        coords /= chord

        return coords

    @staticmethod
    def remove_duplicate_points(
        coords: np.ndarray,
        atol: float = 1.0e-12,
    ) -> np.ndarray:
        """
        Remove duplicated consecutive points.

        Parameters
        ----------
        coords : numpy.ndarray

        atol : float
            Absolute tolerance.

        Returns
        -------
        numpy.ndarray
            Cleaned coordinates.
        """

        GeometryAnalyzer._check_coords(coords)

        cleaned = [coords[0]]

        for point in coords[1:]:

            if not np.allclose(
                point,
                cleaned[-1],
                atol=atol,
            ):
                cleaned.append(point)

        return np.asarray(cleaned)

    @staticmethod
    def repair_orientation(
        coords: np.ndarray,
        orientation: str = "te-le-te",
    ) -> np.ndarray:
        """
        Repair geometry orientation.

        Parameters
        ----------
        coords : numpy.ndarray

        orientation : str
            Desired orientation.

        Returns
        -------
        numpy.ndarray
        """

        GeometryAnalyzer._check_coords(coords)

        current = GeometryAnalyzer.detect_orientation(coords)

        if current == orientation:
            return coords.copy()

        return GeometryAnalyzer.reverse_orientation(coords)

    @staticmethod
    def close_trailing_edge(
        coords: np.ndarray,
    ) -> np.ndarray:
        """
        Close the trailing edge.

        Parameters
        ----------
        coords : numpy.ndarray

        Returns
        -------
        numpy.ndarray
        """

        GeometryAnalyzer._check_coords(coords)

        repaired = coords.copy()

        te = 0.5 * (repaired[0] + repaired[-1])

        repaired[0] = te
        repaired[-1] = te

        return repaired

    @staticmethod
    def open_trailing_edge(
        coords: np.ndarray,
        gap: float,
    ) -> np.ndarray:
        """
        Open the trailing edge.

        Parameters
        ----------
        coords : numpy.ndarray

        gap : float
            Desired trailing-edge gap.

        Returns
        -------
        numpy.ndarray
        """

        GeometryAnalyzer._check_coords(coords)

        repaired = coords.copy()

        repaired[0, 1] = gap * 0.5

        repaired[-1, 1] = -gap * 0.5

        return repaired

    @staticmethod
    def repair(
        coords: np.ndarray,
    ) -> np.ndarray:
        """
        Perform basic geometry repair.

        Parameters
        ----------
        coords : numpy.ndarray

        Returns
        -------
        numpy.ndarray
        """

        coords = GeometryRepair.remove_duplicate_points(coords)

        coords = GeometryRepair.repair_orientation(coords)

        return coords
