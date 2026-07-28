"""
Geometry analysis utilities.
"""

from __future__ import annotations

import numpy as np


class GeometryAnalyzer:
    """
    Geometry analysis algorithms.
    """

    @staticmethod
    def _check_coords(
        coords: np.ndarray,
    ) -> None:
        """
        Validate coordinate array.

        Parameters
        ----------
        coords : numpy.ndarray
            Coordinate array of shape (N, 2).

        Raises
        ------
        ValueError
            If the coordinate array is invalid.
        """

        if coords.ndim != 2:
            raise ValueError("Coordinates must be a 2D array.")

        if coords.shape[1] != 2:
            raise ValueError("Coordinates must have shape (N, 2).")

        if len(coords) < 2:
            raise ValueError("At least two points are required.")

    @staticmethod
    def find_leading_edge(
        coords: np.ndarray,
    ) -> int:
        """
        Return the leading-edge index.
        """

        GeometryAnalyzer._check_coords(coords)

        return int(np.argmin(coords[:, 0]))

    @staticmethod
    def find_trailing_edges(
        coords: np.ndarray,
    ) -> tuple[int, int]:
        """
        Return the two trailing-edge indices.
        """

        GeometryAnalyzer._check_coords(coords)

        return (
            0,
            len(coords) - 1,
        )

    @staticmethod
    def detect_orientation(
        coords: np.ndarray,
    ) -> str:
        """
        Detect coordinate ordering.

        Returns
        -------
        str

            "te-le-te"

            or

            "le-te-le"
        """

        GeometryAnalyzer._check_coords(coords)

        le = GeometryAnalyzer.find_leading_edge(coords)

        if le == 0:
            return "le-te-le"

        return "te-le-te"

    @staticmethod
    def reverse_orientation(
        coords: np.ndarray,
    ) -> np.ndarray:
        """
        Reverse coordinate ordering.
        """

        GeometryAnalyzer._check_coords(coords)

        return coords[::-1].copy()

    @staticmethod
    def split_surfaces(
        coords: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Split coordinates into upper
        and lower surfaces.
        """

        GeometryAnalyzer._check_coords(coords)

        le = GeometryAnalyzer.find_leading_edge(coords)

        upper = coords[: le + 1][::-1]

        lower = coords[le:]

        return (
            upper,
            lower,
        )

    @staticmethod
    def merge_surfaces(
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> np.ndarray:
        """
        Merge upper and lower
        surfaces.
        """

        return np.vstack(
            (
                upper[::-1],
                lower[1:],
            )
        )

    @staticmethod
    def detect_duplicate_points(
        coords: np.ndarray,
        atol: float = 1.0e-12,
    ) -> np.ndarray:
        """
        Detect duplicated consecutive points.

        Parameters
        ----------
        coords : numpy.ndarray

        atol : float
            Absolute tolerance.

        Returns
        -------
        numpy.ndarray
            Duplicate indices.
        """

        GeometryAnalyzer._check_coords(coords)

        duplicates = []

        for i in range(
            1,
            len(coords),
        ):

            if np.allclose(
                coords[i],
                coords[i - 1],
                atol=atol,
            ):
                duplicates.append(i)

        return np.asarray(
            duplicates,
            dtype=int,
        )

    @staticmethod
    def detect_duplicate_le(
        coords: np.ndarray,
        atol: float = 1.0e-12,
    ) -> bool:
        """
        Detect duplicated leading-edge points.
        """

        GeometryAnalyzer._check_coords(coords)

        xmin = np.min(coords[:, 0])

        return (
            np.count_nonzero(
                np.isclose(
                    coords[:, 0],
                    xmin,
                    atol=atol,
                )
            )
            > 1
        )

    @staticmethod
    def detect_duplicate_te(
        coords: np.ndarray,
        atol: float = 1.0e-12,
    ) -> bool:
        """
        Detect duplicated trailing-edge points.
        """

        GeometryAnalyzer._check_coords(coords)

        xmax = np.max(coords[:, 0])

        return (
            np.count_nonzero(
                np.isclose(
                    coords[:, 0],
                    xmax,
                    atol=atol,
                )
            )
            > 1
        )

    @staticmethod
    def trailing_edge_gap(
        coords: np.ndarray,
    ) -> float:
        """
        Compute the trailing-edge gap.

        Parameters
        ----------
        coords : numpy.ndarray

        Returns
        -------
        float
            Distance between the first
            and last point.
        """

        GeometryAnalyzer._check_coords(coords)

        return float(np.linalg.norm(coords[0] - coords[-1]))

    @staticmethod
    def is_closed_trailing_edge(
        coords: np.ndarray,
        atol: float = 1.0e-12,
    ) -> bool:
        """
        Check whether the trailing edge
        is closed.

        Parameters
        ----------
        coords : numpy.ndarray

        atol : float
            Absolute tolerance.

        Returns
        -------
        bool
        """

        return GeometryAnalyzer.trailing_edge_gap(coords) <= atol

    @staticmethod
    def is_open_trailing_edge(
        coords: np.ndarray,
        atol: float = 1.0e-12,
    ) -> bool:
        """
        Check whether the trailing edge
        is open.

        Parameters
        ----------
        coords : numpy.ndarray

        atol : float

        Returns
        -------
        bool
        """

        return not GeometryAnalyzer.is_closed_trailing_edge(
            coords,
            atol=atol,
        )

    @staticmethod
    def chord(
        coords: np.ndarray,
    ) -> float:
        """
        Compute the chord length.

        Parameters
        ----------
        coords : numpy.ndarray

        Returns
        -------
        float
        """

        GeometryAnalyzer._check_coords(coords)

        xmin = np.min(coords[:, 0])
        xmax = np.max(coords[:, 0])

        return float(xmax - xmin)

    @staticmethod
    def arc_length(
        coords: np.ndarray,
    ) -> float:
        """
        Compute the arc length of a polyline.
        """

        GeometryAnalyzer._check_coords(
            coords,
        )

        diff = np.diff(
            coords,
            axis=0,
        )

        length = np.sum(
            np.linalg.norm(
                diff,
                axis=1,
            )
        )

        return float(length)

    @staticmethod
    def area(
        coords: np.ndarray,
    ) -> float:
        """
        Compute the area of a closed polygon
        using the shoelace formula.
        """

        GeometryAnalyzer._check_coords(
            coords,
        )

        x = coords[:, 0]
        y = coords[:, 1]

        area = 0.5 * np.abs(
            np.dot(
                x,
                np.roll(y, -1),
            )
            - np.dot(
                y,
                np.roll(x, -1),
            )
        )

        return float(area)

    @staticmethod
    def normalize(
        coords: np.ndarray,
    ) -> np.ndarray:
        """
        Normalize geometry so that
        the leading edge is at (0,0)
        and the chord is 1.
        """

        GeometryAnalyzer._check_coords(
            coords,
        )

        coords = coords.copy()

        xmin = np.min(coords[:, 0])

        coords[:, 0] -= xmin

        chord = np.max(coords[:, 0]) - np.min(coords[:, 0])

        if chord == 0.0:
            raise ValueError("Zero chord.")

        coords /= chord

        return coords

    @staticmethod
    def bounding_box(
        coords: np.ndarray,
    ) -> tuple[
        float,
        float,
        float,
        float,
    ]:
        """
        Compute the geometry bounding box.

        Returns
        -------
        tuple
            xmin, xmax, ymin, ymax
        """

        GeometryAnalyzer._check_coords(coords)

        return (
            float(np.min(coords[:, 0])),
            float(np.max(coords[:, 0])),
            float(np.min(coords[:, 1])),
            float(np.max(coords[:, 1])),
        )

    @staticmethod
    def centroid(
        coords: np.ndarray,
    ) -> tuple[
        float,
        float,
    ]:
        """
        Compute the centroid
        of the coordinate cloud.
        """

        GeometryAnalyzer._check_coords(coords)

        center = np.mean(
            coords,
            axis=0,
        )

        return (
            float(center[0]),
            float(center[1]),
        )

    @staticmethod
    def surface_length(
        coords: np.ndarray,
    ) -> float:
        """
        Compute the polyline length.

        Parameters
        ----------
        coords : numpy.ndarray

        Returns
        -------
        float
        """

        GeometryAnalyzer._check_coords(coords)

        diff = np.diff(
            coords,
            axis=0,
        )

        return float(
            np.sum(
                np.linalg.norm(
                    diff,
                    axis=1,
                )
            )
        )
