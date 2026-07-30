# src/cfdlab/cad_backend/build123d/translator.py

from __future__ import annotations

from typing import Any

from build123d import Box, Cone, Cylinder, Part, Pos, Sphere

from cfdlab.geometry.airfoil import Airfoil
from cfdlab.geometry.model import GeometryModel
from cfdlab.geometry.primitive import Primitive
from cfdlab.geometry.translator import GeometryTranslator

_DEFAULT_AXIS = (0.0, 0.0, 1.0)


class Build123dGeometryTranslator(GeometryTranslator):
    """
    Translate CFDLab geometry models into Build123d objects.

    CFDLab does not implement solid modelling; it only maps its own
    geometry description onto the Build123d API.
    """

    def translate(
        self,
        geometry: GeometryModel,
    ) -> Part:

        if isinstance(geometry, Airfoil):
            raise NotImplementedError(
                "Airfoil translation is not supported by the "
                "Build123d backend yet."
            )

        if not isinstance(geometry, Primitive):
            raise TypeError(
                "Unsupported geometry type: "
                f"{type(geometry).__name__}"
            )

        builder = self._builders().get(geometry.primitive_type)

        if builder is None:
            raise TypeError(
                "Unsupported primitive type: "
                f"{geometry.primitive_type!r}"
            )

        return builder(geometry)

    # ---------------------------------------------------------
    # Primitive builders
    # ---------------------------------------------------------

    def _builders(self) -> dict[str, Any]:

        return {
            "box": self._build_box,
            "cylinder": self._build_cylinder,
            "sphere": self._build_sphere,
            "cone": self._build_cone,
        }

    def _build_box(self, geometry: Any) -> Part:

        return self._place(
            Box(
                geometry.length,
                geometry.width,
                geometry.height,
            ),
            geometry.origin,
        )

    def _build_cylinder(self, geometry: Any) -> Part:

        self._require_default_axis(geometry.axis)

        return self._place(
            Cylinder(
                geometry.radius,
                geometry.height,
            ),
            geometry.origin,
        )

    def _build_sphere(self, geometry: Any) -> Part:

        return self._place(
            Sphere(
                geometry.radius,
            ),
            geometry.center,
        )

    def _build_cone(self, geometry: Any) -> Part:

        self._require_default_axis(geometry.axis)

        return self._place(
            Cone(
                geometry.bottom_radius,
                geometry.top_radius,
                geometry.height,
            ),
            geometry.origin,
        )

    # ---------------------------------------------------------
    # Internal helpers
    # ---------------------------------------------------------

    def _place(
        self,
        part: Part,
        position: tuple[float, float, float],
    ) -> Part:

        if tuple(position) == (0.0, 0.0, 0.0):
            return part

        return Pos(*position) * part

    def _require_default_axis(
        self,
        axis: tuple[float, float, float],
    ) -> None:

        if tuple(axis) != _DEFAULT_AXIS:
            raise NotImplementedError(
                "The Build123d backend currently only supports "
                "primitives aligned with the +Z axis."
            )
