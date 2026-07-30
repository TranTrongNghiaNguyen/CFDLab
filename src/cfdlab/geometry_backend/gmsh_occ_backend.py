"""Geometry to Gmsh translation."""

from __future__ import annotations

import gmsh
import numpy as np

from cfdlab.geometry.airfoil import Airfoil
from cfdlab.geometry.primitives import (
    Box,
    Cone,
    Cylinder,
    Sphere,
)

from .backend import GeometryBackend


class GmshOCCBackend(GeometryBackend):
    """
    Translate CFDLab geometry objects into Gmsh OCC geometry.
    """

    _TRANSLATORS = {
        Airfoil: "_translate_airfoil",
        Box: "_translate_box",
        Cylinder: "_translate_cylinder",
        Sphere: "_translate_sphere",
        Cone: "_translate_cone",
    }

    def translate(self, geometry):

        method_name = self._TRANSLATORS.get(type(geometry))

        if method_name is None:
            raise TypeError(
                f"Unsupported geometry type: {type(geometry).__name__}"
            )

        getattr(self, method_name)(geometry)

    def _translate_airfoil(
        self,
        airfoil: Airfoil,
    ) -> None:

        upper = np.column_stack(
            (
                airfoil.upper_x,
                airfoil.upper_y,
            )
        )

        lower = np.column_stack(
            (
                airfoil.lower_x,
                airfoil.lower_y,
            )
        )

        coords = np.vstack(
            (
                upper,
                lower[-2:0:-1],
            )
        )

        cleaned = [coords[0]]

        for point in coords[1:]:

            if not np.allclose(
                point,
                cleaned[-1],
                atol=1e-12,
            ):
                cleaned.append(point)

        coords = np.asarray(cleaned)

        if np.allclose(
            coords[0],
            coords[-1],
            atol=1e-12,
        ):
            coords = coords[:-1]

        point_tags = []

        for x, y in coords:

            tag = gmsh.model.occ.addPoint(
                float(x),
                float(y),
                0.0,
            )

            point_tags.append(tag)

        spline = gmsh.model.occ.addSpline(
            point_tags + [point_tags[0]]
        )

        loop = gmsh.model.occ.addCurveLoop(
            [spline]
        )

        gmsh.model.occ.addPlaneSurface(
            [loop]
        )

        gmsh.model.occ.synchronize()

    def _translate_box(
        self,
        box: Box,
    ) -> None:

        x, y, z = box.origin

        gmsh.model.occ.addBox(
            x,
            y,
            z,
            box.length,
            box.width,
            box.height,
        )

        gmsh.model.occ.synchronize()

    def _translate_cylinder(
        self,
        cylinder: Cylinder,
    ) -> None:

        x, y, z = cylinder.origin

        dx, dy, dz = cylinder.axis

        gmsh.model.occ.addCylinder(
            x,
            y,
            z,
            dx * cylinder.height,
            dy * cylinder.height,
            dz * cylinder.height,
            cylinder.radius,
        )

        gmsh.model.occ.synchronize()

    def _translate_sphere(
        self,
        sphere: Sphere,
    ) -> None:

        x, y, z = sphere.center

        gmsh.model.occ.addSphere(
            x,
            y,
            z,
            sphere.radius,
        )

        gmsh.model.occ.synchronize()

    def _translate_cone(
        self,
        cone: Cone,
    ) -> None:

        x, y, z = cone.origin

        dx, dy, dz = cone.axis

        gmsh.model.occ.addCone(
            x,
            y,
            z,
            dx * cone.height,
            dy * cone.height,
            dz * cone.height,
            cone.bottom_radius,
            cone.top_radius,
        )

        gmsh.model.occ.synchronize()

    def __init__(self):

        self._translators = {
            Airfoil: self._translate_airfoil,
            Box: self._translate_box,
            Cylinder: self._translate_cylinder,
            Sphere: self._translate_sphere,
            Cone: self._translate_cone,
        }

    def translate(self, geometry):

        translator = self._translators.get(type(geometry))

        if translator is None:
            raise TypeError(
                f"Unsupported geometry type: {type(geometry).__name__}"
            )

        translator(geometry)