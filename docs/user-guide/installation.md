# Installation

## Requirements

| Requirement | Version |
|---|---|
| Python | 3.12 or later |
| Operating system | Linux |
| pip | 23.0 or later recommended |

CFDLab itself has no compiled dependencies.
The orchestrator core is pure Python and uses only the standard library.
Optional extras pull in scientific packages with compiled wheels.

---

## Install options

### Orchestrator only

```bash
pip install cfdlab
```

Installs the `cfdlab-orchestrator` CLI and the full orchestrator engine.
No CAD, mesh, or solver packages are installed. Python and the standard library are the only dependencies.

This is the correct option for an HPC cluster node or any environment where you only want to drive external programs.

### With numerical analysis tools

```bash
pip install "cfdlab[numerical]"
```

Adds: `numpy`, `scipy`, `pandas`.

### With geometry and meshing tools

```bash
pip install "cfdlab[geometry]"
```

Adds: `gmsh`, `meshio`, `build123d`.

### With visualisation tools

```bash
pip install "cfdlab[visualization]"
```

Adds: `matplotlib`, `pyvista`.

### Everything

```bash
pip install "cfdlab[all]"
```

Equivalent to `numerical + geometry + visualization`.

### Development install

```bash
git clone https://github.com/TranTrongNghiaNguyen/CFDLab.git
cd CFDLab
pip install -e ".[all]"
pip install pytest ruff mypy
```

---

## Verify the install

```bash
cfdlab-orchestrator --help
```

Expected output:

```
usage: cfdlab-orchestrator [-h] [--run] [--resume] [--loop LOOP]
                           [--doctor] [--sweep] [--converge] [--optimize]
                           project
...
```

---

## Installing CAE software

CFDLab orchestrates programs you install separately.
It does not install them for you.

Below are the programs most commonly used with CFDLab and where to get them.

| Program | Type | Source |
|---|---|---|
| Gmsh | Mesher | https://gmsh.info |
| SU2 | CFD solver | https://su2code.github.io |
| OpenFOAM | CFD solver | https://openfoam.org |
| FreeCAD | CAD modeller | https://www.freecad.org |
| CalculiX | FEA solver | http://www.dhondt.de |
| ParaView | Post-processing | https://www.paraview.org |

After installing, verify that each program is on your PATH:

```bash
which gmsh
which SU2_CFD
which simpleFoam
```

If a program is not on PATH, either add its `bin/` directory to PATH or declare the full path in the `command` array of its backend in `project.toml`.

---

## Uninstall

```bash
pip uninstall cfdlab
```

---

## Next steps

→ [Quick start](quickstart.md) — run your first project in five minutes.
