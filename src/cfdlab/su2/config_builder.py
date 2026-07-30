# src/cfdlab/su2/config_builder.py

from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import SU2Config


class SU2ConfigBuilder:
    """
    Fluent builder for SU2 configuration.
    """

    def __init__(self):

        self._config: dict[str, Any] = {}

    # ----------------------------------------------------------
    # Generic
    # ----------------------------------------------------------

    def parameter(
        self,
        key: str,
        value: Any,
    ) -> "SU2ConfigBuilder":

        self._config[key] = value

        return self

    # ----------------------------------------------------------
    # Problem
    # ----------------------------------------------------------

    def solver(
        self,
        solver: str,
    ) -> "SU2ConfigBuilder":

        self._config["SOLVER"] = solver.upper()

        return self

    def direct(self):

        self._config["MATH_PROBLEM"] = "DIRECT"

        return self

    def adjoint(self):

        self._config["MATH_PROBLEM"] = "DISCRETE_ADJOINT"

        return self

    # ----------------------------------------------------------
    # Mesh
    # ----------------------------------------------------------

    def mesh(
        self,
        filename: str | Path,
    ):

        self._config["MESH_FILENAME"] = str(filename)

        return self

    # ----------------------------------------------------------
    # Flow
    # ----------------------------------------------------------

    def freestream(
        self,
        *,
        mach: float,
        aoa: float = 0.0,
        sideslip: float = 0.0,
    ):

        self._config["MACH_NUMBER"] = mach
        self._config["AOA"] = aoa
        self._config["SIDESLIP_ANGLE"] = sideslip

        return self

    def reynolds(
        self,
        value: float,
    ):

        self._config["REYNOLDS_NUMBER"] = value

        return self

    # ----------------------------------------------------------
    # Reference values
    # ----------------------------------------------------------

    def reference(
        self,
        *,
        area: float,
        length: float,
    ):

        self._config["REF_AREA"] = area
        self._config["REF_LENGTH"] = length

        return self

    # ----------------------------------------------------------
    # Boundary
    # ----------------------------------------------------------

    def wall(
        self,
        *markers: str,
    ):

        self._config["MARKER_EULER"] = markers

        return self

    def farfield(
        self,
        *markers: str,
    ):

        self._config["MARKER_FAR"] = markers

        return self

    def symmetry(
        self,
        *markers: str,
    ):

        self._config["MARKER_SYM"] = markers

        return self

    # ----------------------------------------------------------
    # Output
    # ----------------------------------------------------------

    def output_paraview(self):

        self._config["OUTPUT_FORMAT"] = "PARAVIEW"

        return self

    def history(
        self,
        *fields: str,
    ):

        self._config["HISTORY_OUTPUT"] = fields

        return self

    # ----------------------------------------------------------
    # Solver controls
    # ----------------------------------------------------------

    def iterations(
        self,
        value: int,
    ):

        self._config["ITER"] = value

        return self

    def cfl(
        self,
        value: float,
    ):

        self._config["CFL_NUMBER"] = value

        return self

    # ----------------------------------------------------------
    # Build
    # ----------------------------------------------------------

    def build(
        self,
        filename: str | Path,
    ) -> SU2Config:

        cfg = SU2Config(filename)

        cfg.update(self._config)

        return cfg