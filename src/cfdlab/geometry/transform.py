"""
Geometry transformation utilities.
"""

from __future__ import annotations

import numpy as np

from .analyzer import GeometryAnalyzer


class GeometryTransform:
    """
    Geometry transformation algorithms.
    """

    @staticmethod
    def translate(
        coords: np.ndarray,
        dx: float = 0.0,
        dy: float = 0.0,
    ) -> np.ndarray:
        """
        Translate geometry.

        Parameters
        ----------
        coords : numpy.ndarray

        dx : float
            Translation in x direction.

        dy : float
            Translation in y direction.

        Returns
        -------
        numpy.ndarray
        """

        GeometryAnalyzer._check_coords(coords)

        translated = coords.copy()

        translated[:, 0] += dx
        translated[:, 1] += dy

        return translated

    @staticmethod
    def scale(
        coords: np.ndarray,
        sx: float = 1.0,
        sy: float = 1.0,
        center: tuple[float, float] = (0.0, 0.0),
    ) -> np.ndarray:
        """
        Scale geometry.

        Parameters
        ----------
        coords : numpy.ndarray

        sx : float
            Scale factor in x.

        sy : float
            Scale factor in y.

        center : tuple
            Scaling center.

        Returns
        -------
        numpy.ndarray
        """

        GeometryAnalyzer._check_coords(coords)

        cx, cy = center

        scaled = coords.copy()

        scaled[:, 0] = (scaled[:, 0] - cx) * sx + cx

        scaled[:, 1] = (scaled[:, 1] - cy) * sy + cy

        return scaled

    @staticmethod
    def rotate(
        coords: np.ndarray,
        angle: float,
        center: tuple[float, float] = (0.0, 0.0),
    ) -> np.ndarray:
        """
        Rotate geometry.

        Parameters
        ----------
        coords : numpy.ndarray

        angle : float
            Rotation angle (degrees).

        center : tuple
            Rotation center.

        Returns
        -------
        numpy.ndarray
        """

        GeometryAnalyzer._check_coords(coords)

        theta = np.deg2rad(angle)

        c = np.cos(theta)
        s = np.sin(theta)

        cx, cy = center

        rotated = coords.copy()

        x = rotated[:, 0] - cx
        y = rotated[:, 1] - cy

        rotated[:, 0] = c * x - s * y + cx

        rotated[:, 1] = s * x + c * y + cy

        return rotated

    @staticmethod
    def mirror_x(
        coords: np.ndarray,
    ) -> np.ndarray:
        """
        Mirror about the x-axis.
        """

        GeometryAnalyzer._check_coords(coords)

        mirrored = coords.copy()

        mirrored[:, 1] *= -1.0

        return mirrored

    @staticmethod
    def mirror_y(
        coords: np.ndarray,
    ) -> np.ndarray:
        """
        Mirror about the y-axis.
        """

        GeometryAnalyzer._check_coords(coords)

        mirrored = coords.copy()

        mirrored[:, 0] *= -1.0

        return mirrored

    @staticmethod
    def transform(
        coords: np.ndarray,
        *,
        dx: float = 0.0,
        dy: float = 0.0,
        sx: float = 1.0,
        sy: float = 1.0,
        angle: float = 0.0,
        center: tuple[float, float] = (0.0, 0.0),
    ) -> np.ndarray:
        """
        Apply multiple transformations.

        Order
        -----
        Scale -> Rotate -> Translate
        """

        transformed = GeometryTransform.scale(
            coords,
            sx=sx,
            sy=sy,
            center=center,
        )

        transformed = GeometryTransform.rotate(
            transformed,
            angle=angle,
            center=center,
        )

        transformed = GeometryTransform.translate(
            transformed,
            dx=dx,
            dy=dy,
        )

        return transformed
