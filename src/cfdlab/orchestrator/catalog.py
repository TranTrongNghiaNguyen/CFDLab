"""Catalog of ready-to-copy backend command templates.

The orchestrator core is intentionally generic: a backend is just an argv
command template. This module provides named presets for common CAE programs so
users can bootstrap a project quickly, inspect what will be launched, then edit
paths and arguments for their workstation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

StageName = Literal["cad", "mesh", "solve", "post"]


@dataclass(frozen=True, slots=True)
class BackendPreset:
    """A reusable command template for one external engineering program."""

    name: str
    stage: StageName
    command: tuple[str, ...]
    description: str
    parameters: dict[str, object]


def _preset(name: str, stage: StageName, command: tuple[str, ...], description: str, parameters: dict[str, object] | None = None) -> BackendPreset:
    return BackendPreset(name=name, stage=stage, command=command, description=description, parameters=parameters or {})


_PRESETS: dict[str, BackendPreset] = {
    "freecad-step": _preset(
        "freecad-step",
        "cad",
        (
            "FreeCADCmd",
            "make_geometry.py",
            "--length",
            "{geometry.length}",
            "--height",
            "{geometry.height}",
            "--output",
            "{geometry.output}",
        ),
        "Run a FreeCAD Python script that exports a STEP geometry file.",
        {"geometry": {"length": 1.0, "height": 0.2, "output": "model.step"}},
    ),
    "gmsh-step-3d": _preset(
        "gmsh-step-3d",
        "mesh",
        ("gmsh", "{mesh.input}", "-clmax", "{mesh.size}", "-3", "-o", "{mesh.output}"),
        "Generate a 3D mesh from a CAD STEP/BREP/IGES file using Gmsh.",
        {"mesh": {"input": "model.step", "size": 0.01, "output": "mesh.su2"}},
    ),
    "gmsh-geo-2d": _preset(
        "gmsh-geo-2d",
        "mesh",
        ("gmsh", "{mesh.geo}", "-clmax", "{mesh.size}", "-2", "-o", "{mesh.output}"),
        "Generate a 2D mesh from a .geo script using Gmsh.",
        {"mesh": {"geo": "model.geo", "size": 0.01, "output": "mesh.su2"}},
    ),
    "su2-serial": _preset(
        "su2-serial",
        "solve",
        ("SU2_CFD", "{solve.config}"),
        "Run SU2 in serial mode from an existing case.cfg file.",
        {"solve": {"config": "case.cfg"}},
    ),
    "su2-mpi": _preset(
        "su2-mpi",
        "solve",
        ("mpirun", "-np", "{solve.ranks}", "SU2_CFD", "{solve.config}"),
        "Run SU2 through an MPI launcher.",
        {"solve": {"config": "case.cfg", "ranks": 4}},
    ),
    "openfoam-simplefoam": _preset(
        "openfoam-simplefoam",
        "solve",
        ("simpleFoam", "-case", "{solve.case}"),
        "Run an existing OpenFOAM steady incompressible case.",
        {"solve": {"case": "."}},
    ),
    "openfoam-pimplefoam": _preset(
        "openfoam-pimplefoam",
        "solve",
        ("pimpleFoam", "-case", "{solve.case}"),
        "Run an existing OpenFOAM transient case.",
        {"solve": {"case": "."}},
    ),
    "paraview-pvpython": _preset(
        "paraview-pvpython",
        "post",
        ("pvpython", "postprocess.py", "--case", "{post.case}", "--format", "{post.format}"),
        "Run a ParaView Python post-processing script.",
        {"post": {"case": ".", "format": "vtk"}},
    ),
}


def list_presets(stage: StageName | None = None) -> list[BackendPreset]:
    """Return built-in backend presets, optionally filtered by workflow stage."""

    presets = list(_PRESETS.values())
    if stage is not None:
        presets = [preset for preset in presets if preset.stage == stage]
    return sorted(presets, key=lambda item: (item.stage, item.name))


def get_preset(name: str) -> BackendPreset:
    """Return one preset by name."""

    try:
        return _PRESETS[name]
    except KeyError as error:
        raise KeyError(f"unknown backend preset '{name}'") from error


def render_preset_toml(name: str, backend_name: str | None = None) -> str:
    """Render a preset as a TOML snippet ready to paste into a project file."""

    preset = get_preset(name)
    backend = backend_name or preset.name.replace("-", "_")
    command = ", ".join(_quote(item) for item in preset.command)
    return f"""# {preset.description}
[workflow]
{preset.stage} = \"{backend}\"

[backends.{backend}]
command = [{command}]
"""


def _quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
