"""Backend capability/profile declarations for open-source and commercial CAE tools."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from shutil import which


class ToolKind(StrEnum):
    CAD = "cad"
    MESH = "mesh"
    SOLVER = "solver"
    POST = "post"
    SCRIPT = "script"


@dataclass(frozen=True, slots=True)
class BackendProfile:
    """Describes what an external tool can do; it does not implement that tool."""

    name: str
    kind: ToolKind
    executable: str
    capabilities: tuple[str, ...] = ()
    input_formats: tuple[str, ...] = ()
    output_formats: tuple[str, ...] = ()
    open_source: bool = False
    requires_license: bool = False
    supports_mpi: bool = False
    vendor: str | None = None

    def supports(self, capability: str) -> bool:
        return capability in self.capabilities or (capability == "mpi" and self.supports_mpi)

    def resolve(self) -> str | None:
        return which(self.executable)


DEFAULT_PROFILES: dict[str, BackendProfile] = {
    "freecad": BackendProfile("freecad", ToolKind.CAD, "FreeCADCmd", ("cad", "parametric", "batch"), ("py",), ("step", "stl"), True),
    "gmsh": BackendProfile("gmsh", ToolKind.MESH, "gmsh", ("mesh", "2d", "3d", "batch"), ("geo", "step"), ("msh", "su2"), True),
    "su2": BackendProfile("su2", ToolKind.SOLVER, "SU2_CFD", ("cfd", "compressible", "incompressible", "adjoint", "mpi"), ("cfg", "su2"), ("dat", "csv"), True, supports_mpi=True),
    "openfoam": BackendProfile("openfoam", ToolKind.SOLVER, "simpleFoam", ("cfd", "incompressible", "mpi"), ("foam",), ("foam",), True, supports_mpi=True),
    "paraview": BackendProfile("paraview", ToolKind.POST, "pvpython", ("post", "visualization", "batch"), ("vtk", "foam"), ("png", "csv"), True),
    "nx": BackendProfile("nx", ToolKind.CAD, "run_journal", ("cad", "commercial", "parametric", "batch"), ("py", "journal"), ("step", "parasolid"), False, True, vendor="Siemens"),
    "fluent": BackendProfile("fluent", ToolKind.SOLVER, "fluent", ("cfd", "commercial", "mpi"), ("cas", "jou"), ("dat", "cas"), False, True, True, "Ansys"),
    "abaqus": BackendProfile("abaqus", ToolKind.SOLVER, "abaqus", ("fea", "commercial", "mpi"), ("inp",), ("odb",), False, True, True, "Dassault Systemes"),
    "nastran": BackendProfile("nastran", ToolKind.SOLVER, "nastran", ("fea", "aeroelastic", "commercial"), ("bdf", "dat"), ("op2", "f06"), False, True, vendor="MSC/Siemens"),
}


def get_profile(name: str) -> BackendProfile:
    return DEFAULT_PROFILES[name]


def list_profiles() -> list[BackendProfile]:
    return sorted(DEFAULT_PROFILES.values(), key=lambda profile: profile.name)
