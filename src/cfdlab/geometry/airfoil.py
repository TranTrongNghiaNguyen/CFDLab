"""
Airfoil geometry.
"""

from __future__ import annotations

import numpy as np

from .airfoil_analyzer import AirfoilAnalyzer
from .interpolation import GeometryInterpolation
from .io import AirfoilIO
from .plotter import GeometryPlotter
from .transform import GeometryTransform


class Airfoil:
    """
    Airfoil geometry.
    """

    def __init__(
        self,
        upper_x,
        upper_y,
        lower_x=None,
        lower_y=None,
        name="Airfoil",
    ):
        """
        Parameters
        ----------
        upper_x, upper_y
            Upper surface coordinates.

        lower_x, lower_y
            Lower surface coordinates.

        name : str
            Airfoil name.
        """

        self.upper_x = np.asarray(
            upper_x,
            dtype=float,
        )
        self.upper_y = np.asarray(
            upper_y,
            dtype=float,
        )

        if lower_x is None:
            lower_x = upper_x

        if lower_y is None:
            lower_y = upper_y

        self.lower_x = np.asarray(
            lower_x,
            dtype=float,
        )
        self.lower_y = np.asarray(
            lower_y,
            dtype=float,
        )

        self.name = name

        self.plotter = GeometryPlotter()

    @classmethod
    def naca(
        cls,
        code: str,
        n_points: int = 200,
    ):
        """
        Create a NACA 4-digit airfoil.
        """

        from .naca import generate_naca4

        xu, yu, xl, yl = generate_naca4(
            code,
            n_points,
        )

        return cls(
            xu,
            yu,
            xl,
            yl,
            name=f"NACA{code}",
        )

    @classmethod
    def from_dat(
        cls,
        filename,
    ):
        """
        Create an airfoil from a DAT file.

        Parameters
        ----------
        filename : str or Path
            DAT file.

        Returns
        -------
        Airfoil
        """

        (
            name,
            upper_x,
            upper_y,
            lower_x,
            lower_y,
        ) = AirfoilIO.read_dat(filename)

        return cls(
            upper_x,
            upper_y,
            lower_x,
            lower_y,
            name=name,
        )

    @property
    def x(self):
        """
        Temporary compatibility property.
        """

        return self.upper_x

    @property
    def y(self):
        """
        Temporary compatibility property.
        """

        return self.upper_y

    def upper_surface(
        self,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Return upper surface coordinates.
        """

        return (
            self.upper_x,
            self.upper_y,
        )

    def lower_surface(
        self,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Return lower surface coordinates.
        """

        return (
            self.lower_x,
            self.lower_y,
        )

    def _from_surfaces(
        self,
        upper: np.ndarray,
        lower: np.ndarray,
    ):
        """
        Create a new Airfoil from
        transformed surfaces.
        """

        return type(self)(
            upper[:, 0],
            upper[:, 1],
            lower[:, 0],
            lower[:, 1],
            name=self.name,
        )

    def _upper_coords(
        self,
    ) -> np.ndarray:
        """
        Return upper surface coordinates
        as an (N,2) array.
        """

        return np.column_stack(
            (
                self.upper_x,
                self.upper_y,
            )
        )

    def _lower_coords(
        self,
    ) -> np.ndarray:
        """
        Return lower surface coordinates
        as an (N,2) array.
        """

        return np.column_stack(
            (
                self.lower_x,
                self.lower_y,
            )
        )

    def leading_edge(
        self,
    ) -> tuple[float, float]:
        """
        Return leading edge coordinates.
        """

        x = 0.5 * (self.upper_x[0] + self.lower_x[0])

        y = 0.5 * (self.upper_y[0] + self.lower_y[0])

        return (
            float(x),
            float(y),
        )

    def trailing_edge(
        self,
    ) -> tuple[float, float]:
        """
        Return trailing edge coordinates.
        """

        x = 0.5 * (self.upper_x[-1] + self.lower_x[-1])

        y = 0.5 * (self.upper_y[-1] + self.lower_y[-1])

        return (
            float(x),
            float(y),
        )

    def chord(
        self,
    ) -> float:
        """
        Return the chord length.
        """

        return AirfoilAnalyzer.chord(
            self._upper_coords(),
            self._lower_coords(),
        )

    def maximum_thickness(
        self,
    ) -> float:
        """
        Return the maximum airfoil thickness.
        """

        return AirfoilAnalyzer.maximum_thickness(
            self._upper_coords(),
            self._lower_coords(),
        )

    def minimum_thickness(
        self,
    ) -> float:
        """
        Return the minimum airfoil thickness.
        """

        return AirfoilAnalyzer.minimum_thickness(
            self._upper_coords(),
            self._lower_coords(),
        )

    def maximum_camber(
        self,
    ) -> float:
        """
        Return the maximum camber.
        """

        return AirfoilAnalyzer.maximum_camber(
            self._upper_coords(),
            self._lower_coords(),
        )

    def minimum_camber(
        self,
    ) -> float:
        """
        Return the minimum camber.
        """

        return AirfoilAnalyzer.minimum_camber(
            self._upper_coords(),
            self._lower_coords(),
        )

    def thickness_distribution(
        self,
    ) -> np.ndarray:
        """
        Return thickness distribution.
        """

        return AirfoilAnalyzer.thickness_distribution(
            self._upper_coords(),
            self._lower_coords(),
        )

    def camber_distribution(
        self,
    ) -> np.ndarray:
        """
        Return camber distribution.
        """

        return AirfoilAnalyzer.camber_distribution(
            self._upper_coords(),
            self._lower_coords(),
        )

    def maximum_thickness_location(
        self,
    ) -> float:
        """
        Return the maximum thickness location.
        """

        return AirfoilAnalyzer.maximum_thickness_location(
            self._upper_coords(),
            self._lower_coords(),
        )

    def maximum_camber_location(
        self,
    ) -> float:
        """
        Return the maximum camber location.
        """

        return AirfoilAnalyzer.maximum_camber_location(
            self._upper_coords(),
            self._lower_coords(),
        )

    def relative_thickness(
        self,
    ) -> float:
        """
        Return the relative thickness (t/c).
        """

        return AirfoilAnalyzer.relative_thickness(
            self._upper_coords(),
            self._lower_coords(),
        )

    def translate(
        self,
        dx: float = 0.0,
        dy: float = 0.0,
    ):
        """
        Translate the airfoil.
        """

        upper = np.column_stack(
            (
                self.upper_x,
                self.upper_y,
            )
        )

        lower = np.column_stack(
            (
                self.lower_x,
                self.lower_y,
            )
        )

        upper = GeometryTransform.translate(
            upper,
            dx=dx,
            dy=dy,
        )

        lower = GeometryTransform.translate(
            lower,
            dx=dx,
            dy=dy,
        )

        return self._from_surfaces(upper, lower)

    def scale(
        self,
        sx: float = 1.0,
        sy: float = 1.0,
        center=(0.0, 0.0),
    ):
        """
        Scale the airfoil.
        """

        upper = np.column_stack(
            (
                self.upper_x,
                self.upper_y,
            )
        )

        lower = np.column_stack(
            (
                self.lower_x,
                self.lower_y,
            )
        )

        upper = GeometryTransform.scale(
            upper,
            sx=sx,
            sy=sy,
            center=center,
        )

        lower = GeometryTransform.scale(
            lower,
            sx=sx,
            sy=sy,
            center=center,
        )

        return self._from_surfaces(upper, lower)

    def rotate(
        self,
        angle: float,
        center=(0.0, 0.0),
    ):
        """
        Rotate the airfoil.
        """

        upper = np.column_stack(
            (
                self.upper_x,
                self.upper_y,
            )
        )

        lower = np.column_stack(
            (
                self.lower_x,
                self.lower_y,
            )
        )

        upper = GeometryTransform.rotate(
            upper,
            angle=angle,
            center=center,
        )

        lower = GeometryTransform.rotate(
            lower,
            angle=angle,
            center=center,
        )

        return self._from_surfaces(upper, lower)

    def mirror_x(
        self,
    ):
        """
        Mirror the airfoil about the x-axis.
        """

        upper = np.column_stack(
            (
                self.upper_x,
                self.upper_y,
            )
        )

        lower = np.column_stack(
            (
                self.lower_x,
                self.lower_y,
            )
        )

        upper = GeometryTransform.mirror_x(upper)

        lower = GeometryTransform.mirror_x(lower)

        return self._from_surfaces(upper, lower)

    def mirror_y(
        self,
    ):
        """
        Mirror the airfoil about the y-axis.
        """

        upper = np.column_stack(
            (
                self.upper_x,
                self.upper_y,
            )
        )

        lower = np.column_stack(
            (
                self.lower_x,
                self.lower_y,
            )
        )

        upper = GeometryTransform.mirror_y(upper)

        lower = GeometryTransform.mirror_y(lower)

        return self._from_surfaces(upper, lower)

    def resample(
        self,
        n_points: int = 200,
        spacing: str = "cosine",
    ):
        """
        Resample the airfoil.

        Parameters
        ----------
        n_points : int
            Number of points on each surface.

        spacing : str
            Point spacing method.

        Returns
        -------
        Airfoil
        """

        (
            upper_x,
            upper_y,
            lower_x,
            lower_y,
        ) = GeometryInterpolation.resample_airfoil(
            self.upper_x,
            self.upper_y,
            self.lower_x,
            self.lower_y,
            n_points=n_points,
            spacing=spacing,
        )

        return type(self)(
            upper_x,
            upper_y,
            lower_x,
            lower_y,
            name=self.name,
        )

    def plot(self):
        """
        Plot the airfoil geometry.
        """

        self.plotter.plot(
            self.upper_x,
            self.upper_y,
            self.lower_x,
            self.lower_y,
            title=self.name,
        )

    def export_dat(
        self,
        filename,
    ):
        """
        Export the airfoil to a DAT file.
        """

        AirfoilIO.write_dat(
            filename=filename,
            upper_x=self.upper_x,
            upper_y=self.upper_y,
            lower_x=self.lower_x,
            lower_y=self.lower_y,
            name=self.name,
        )

    def __repr__(self):

        return f"Airfoil(" f"name='{self.name}'" f")"
