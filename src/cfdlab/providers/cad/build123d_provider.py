"""
Build123d provider.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import importlib

from cfdlab.geometry.primitives import Box
from cfdlab.geometry.primitives import Cone
from cfdlab.geometry.primitives import Cylinder
from cfdlab.geometry.primitives import Sphere

from cfdlab.providers.cad.capability import CADCapability
from cfdlab.system import Dependency

from .provider import CADProvider


class Build123dProvider(CADProvider):
    """
    Build123d CAD provider.
    """

    def __init__(self):

        self._module = None

    @property
    def name(self) -> str:

        return "build123d"

    def available(self) -> bool:

        return Dependency.installed("build123d")

    def load(self):

        if self._module is None:

            self._module = importlib.import_module(
                "build123d"
            )

        return self._module

    def create(self, geometry,):

        b3d = self.load()

        if isinstance(geometry, Box):

            return b3d.Box(
                geometry.length,
                geometry.width,
                geometry.height,
            )

        if isinstance(geometry, Cylinder):

            return b3d.Cylinder(
                geometry.radius,
                geometry.height,
            )

        if isinstance(geometry, Sphere):

            return b3d.Sphere(
                geometry.radius,
            )

        if isinstance(geometry, Cone):

            return b3d.Cone(
                geometry.bottom_radius,
                geometry.top_radius,
                geometry.height,
            )

        raise TypeError(
            f"Unsupported geometry: {type(geometry).__name__}"
        )

    _CAPABILITIES = frozenset({
        CADCapability.CREATE,
        CADCapability.IMPORT,
        CADCapability.EXPORT,
    })

    _IMPORT_FORMATS = {
        "step",
        "stp",
        "iges",
        "igs",
        "brep",
        "stl",
    }

    _EXPORT_FORMATS = {
        "step",
        "stp",
        "iges",
        "igs",
        "brep",
        "stl",
    }

    def supported_import_formats(self) -> set[str]:
        return self._IMPORT_FORMATS.copy()


    def supported_export_formats(self) -> set[str]:
        return self._EXPORT_FORMATS.copy()


    def import_file(
        self,
        path: Path,
    ) -> Any:
        """
        Import a CAD model.
        """

        raise NotImplementedError


    def export_file(
        self,
        model: Any,
        path: Path,
    ) -> None:
        raise NotImplementedError

    def _export_step(
        self,
        model: Any,
        path: Path,
    ) -> None:
        """
        Export a model as STEP.
        """

        b3d = self.load()

        b3d.export_step(
            model,
            str(path),
        )


    def _export_stl(
        self,
        model: Any,
        path: Path,
    ) -> None:
        """
        Export a model as STL.
        """

        b3d = self.load()

        b3d.export_stl(
            model,
            str(path),
        )


    def _export_brep(
        self,
        model: Any,
        path: Path,
    ) -> None:
        """
        Export a model as BREP.
        """

        b3d = self.load()

        model.export_brep(
            str(path),
        )

    _EXPORTERS = {
        ".step": _export_step,
        ".stp": _export_step,
        ".stl": _export_stl,
        ".brep": _export_brep,
    }

    def export_file(
        self,
        model: Any,
        path: Path,
    ) -> None:
        """
        Export a model to a CAD file.
        """

        path = Path(path)

        exporter = self._EXPORTERS.get(
            path.suffix.lower(),
        )

        if exporter is None:
            raise ValueError(
                f"Unsupported export format: {path.suffix}"
            )

        exporter(
            self,
            model,
            path,
        )