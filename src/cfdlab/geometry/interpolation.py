"""
Geometry interpolation utilities.
"""

from __future__ import annotations

import numpy as np

from .analyzer import GeometryAnalyzer


class GeometryInterpolation:
    """
    Geometry interpolation algorithms.
    """

    @staticmethod
    def uniform_spacing(
        n_points: int,
    ) -> np.ndarray:
        """
        Generate uniformly spaced coordinates.

        Parameters
        ----------
        n_points : int

        Returns
        -------
        numpy.ndarray
        """

        if n_points < 2:
            raise ValueError("At least two points are required.")

        return np.linspace(
            0.0,
            1.0,
            n_points,
        )

    @staticmethod
    def cosine_spacing(
        n_points: int,
    ) -> np.ndarray:
        """
        Generate cosine-spaced coordinates.

        Parameters
        ----------
        n_points : int

        Returns
        -------
        numpy.ndarray
        """

        if n_points < 2:
            raise ValueError("At least two points are required.")

        theta = np.linspace(
            0.0,
            np.pi,
            n_points,
        )

        return (1.0 - np.cos(theta)) / 2.0

    @staticmethod
    def interpolate_surface(
        x: np.ndarray,
        y: np.ndarray,
        x_new: np.ndarray,
    ) -> np.ndarray:
        """
        Interpolate one surface.

        Parameters
        ----------
        x : numpy.ndarray

        y : numpy.ndarray

        x_new : numpy.ndarray

        Returns
        -------
        numpy.ndarray
        """

        if len(x) != len(y):
            raise ValueError("x and y must have the same length.")

        order = np.argsort(x)

        x_sorted = x[order]

        y_sorted = y[order]

        return np.interp(
            x_new,
            x_sorted,
            y_sorted,
        )

    @staticmethod
    def resample(
        coords: np.ndarray,
        n_points: int = 200,
        spacing: str = "cosine",
    ) -> np.ndarray:
        """
        Resample geometry.

        Parameters
        ----------
        coords : numpy.ndarray

        n_points : int

        spacing : {"uniform", "cosine"}

        Returns
        -------
        numpy.ndarray
        """

        GeometryAnalyzer._check_coords(coords)

        if spacing == "uniform":

            x_new = GeometryInterpolation.uniform_spacing(n_points)

        elif spacing == "cosine":

            x_new = GeometryInterpolation.cosine_spacing(n_points)

        else:

            raise ValueError("Unknown spacing method.")

        y_new = GeometryInterpolation.interpolate_surface(
            coords[:, 0],
            coords[:, 1],
            x_new,
        )

        return np.column_stack(
            (
                x_new,
                y_new,
            )
        )

    @staticmethod
    def resample_airfoil(
        upper_x: np.ndarray,
        upper_y: np.ndarray,
        lower_x: np.ndarray,
        lower_y: np.ndarray,
        n_points: int = 200,
        spacing: str = "cosine",
    ):
        """
        Resample upper and lower surfaces.

        Returns
        -------
        tuple
            (xu, yu, xl, yl)
        """

        upper = np.column_stack(
            (
                upper_x,
                upper_y,
            )
        )

        lower = np.column_stack(
            (
                lower_x,
                lower_y,
            )
        )

        upper = GeometryInterpolation.resample(
            upper,
            n_points=n_points,
            spacing=spacing,
        )

        lower = GeometryInterpolation.resample(
            lower,
            n_points=n_points,
            spacing=spacing,
        )

        return (
            upper[:, 0],
            upper[:, 1],
            lower[:, 0],
            lower[:, 1],
        )
