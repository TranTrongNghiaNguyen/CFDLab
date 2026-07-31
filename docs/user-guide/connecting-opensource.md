# Connecting open-source CAE software

This guide provides ready-to-use command templates for common open-source CAE programs.
Copy the relevant section into your `project.toml` and adjust paths and parameters.

CFDLab does not modify these programs. It calls them with an argument vector and
waits for them to exit. No special integration code is required.

---

## Gmsh

[Gmsh](https://gmsh.info) is an open-source 3D finite element mesh generator.

### Install

```bash
# Ubuntu/Debian
apt install gmsh

# pip (Python API only)
pip install gmsh

# Or download the binary from https://gmsh.info/#Download
```

Verify: `which gmsh`

### Command template — meshing a STEP file

```toml
[backends.gmsh_backend]
command = [
  "gmsh", "geometry/wing.step",
  "-clmax", "{mesh.size}",
  "-clmin", "{mesh.size_min}",
  "-3",                            # generate 3D mesh
  "-format", "su2",
  "-o", "mesh/wing.su2"
]
timeout = 600
```

### Command template — running a Gmsh script

```toml
[backends.gmsh_backend]
command = [
  "gmsh", "scripts/mesh.geo",
  "-setnumber", "lc", "{mesh.size}",
  "-setnumber", "layers", "{mesh.layers}",
  "-3",
  "-o", "mesh/wing.su2"
]
```

### Command template — with Python script

```toml
[backends.gmsh_backend]
command = [
  "python", "scripts/build_mesh.py",
  "--size",    "{mesh.size}",
  "--layers",  "{mesh.layers}",
  "--output",  "mesh/wing.su2"
]
```

### Node declaration

```toml
[[nodes]]
id         = "mesh"
stage      = "mesh"
backend    = "gmsh_backend"
depends_on = ["cad"]
consumes   = ["geometry/wing.step"]
produces   = ["mesh/wing.su2"]
```

---

## SU2

[SU2](https://su2code.github.io) is an open-source suite of computational tools
for multi-physics simulation and design.

### Install

Download pre-built binaries from https://su2code.github.io/download.html
and add the `bin/` directory to PATH:

```bash
export SU2_HOME=/opt/SU2
export PATH=$PATH:$SU2_HOME/bin
```

Verify: `which SU2_CFD`

### Command template — Euler/RANS simulation

```toml
[backends.su2_backend]
command  = ["SU2_CFD", "euler.cfg"]
cwd      = "solve/"
env      = {OMP_NUM_THREADS = "8", SU2_HOME = "/opt/SU2"}
timeout  = 7200
```

The solver reads its configuration from `euler.cfg` in the `cwd` directory.
Parameters that change between runs (Mach number, angle of attack) are typically
written into `euler.cfg` by a pre-processing script, or embedded directly:

```toml
[backends.su2_backend]
command = [
  "SU2_CFD", "euler.cfg",
  "--MACH_NUMBER", "{solve.mach}",
  "--AOA", "{solve.alpha}"
]
```

Note: SU2's command-line parameter override syntax varies by version.
Check your SU2 version's `--help` output.

### Parallel SU2 with MPI

```toml
[backends.su2_backend]
command  = ["mpirun", "-np", "{solve.ranks}", "SU2_CFD", "euler.cfg"]
cwd      = "solve/"
timeout  = 14400
```

### Node declaration

```toml
[[nodes]]
id         = "solve"
stage      = "solve"
backend    = "su2_backend"
depends_on = ["mesh"]
consumes   = ["mesh/wing.su2", "solve/euler.cfg"]
produces   = ["solve/flow.dat", "solve/surface_flow.csv"]
```

---

## OpenFOAM

[OpenFOAM](https://openfoam.org) is an open-source CFD toolbox.

### Install

```bash
# Ubuntu 22.04+
add-apt-repository http://dl.openfoam.org/ubuntu
apt update
apt install openfoam11
```

Source the OpenFOAM environment before running CFDLab:

```bash
source /opt/openfoam11/etc/bashrc
cfdlab-orchestrator project.toml
```

Verify: `which simpleFoam`

### Command template — blockMesh + simpleFoam

```toml
[backends.blockmesh_backend]
command = ["blockMesh"]
cwd     = "openfoam_case/"

[backends.simplefoam_backend]
command = ["simpleFoam"]
cwd     = "openfoam_case/"
env     = {OMP_NUM_THREADS = "4"}
timeout = 7200
```

### Command template — using a shell script wrapper

For OpenFOAM cases that require several utilities in sequence (snappyHexMesh,
decomposePar, mpirun, reconstructPar), a shell script wrapper is cleaner:

```bash
#!/bin/bash
# run_openfoam.sh
source /opt/openfoam11/etc/bashrc
cd "$1"
blockMesh
decomposePar
mpirun -np "$2" simpleFoam
reconstructPar
```

```toml
[backends.openfoam_backend]
command = ["bash", "run_openfoam.sh", "openfoam_case/", "{solve.ranks}"]
timeout = 14400
```

### Passing parameters to OpenFOAM

Use `sed` or a Python script to substitute values into OpenFOAM dictionaries
before calling the solver:

```toml
[backends.prepare_backend]
command = [
  "python", "scripts/prepare_case.py",
  "--re",   "{solve.reynolds}",
  "--mach", "{solve.mach}",
  "--case", "openfoam_case/"
]

[backends.solve_backend]
command = ["simpleFoam"]
cwd     = "openfoam_case/"
```

### Node declaration

```toml
[[nodes]]
id         = "prepare"
stage      = "mesh"
backend    = "prepare_backend"
produces   = ["openfoam_case/constant/polyMesh/points"]

[[nodes]]
id         = "solve"
stage      = "solve"
backend    = "solve_backend"
depends_on = ["prepare"]
produces   = ["openfoam_case/postProcessing/forces/0/force.dat"]
```

---

## FreeCAD

[FreeCAD](https://www.freecad.org) is an open-source parametric CAD modeller.

### Install

```bash
apt install freecad
# or download AppImage from https://www.freecad.org/downloads.php
```

Verify: `which FreeCADCmd`

### Command template — parametric model

```toml
[backends.freecad_backend]
command = [
  "FreeCADCmd", "scripts/build_wing.py",
  "--chord",  "{geometry.chord:.4f}",
  "--span",   "{geometry.span:.4f}",
  "--output", "geometry/wing.step"
]
```

The Python script `build_wing.py` uses the FreeCAD Python API to build the model
and export a STEP file. CFDLab passes geometry parameters as command-line arguments.

### Example FreeCAD script (build_wing.py)

```python
import argparse
import FreeCAD
import Part

parser = argparse.ArgumentParser()
parser.add_argument("--chord", type=float)
parser.add_argument("--span", type=float)
parser.add_argument("--output", type=str)
args = parser.parse_args()

doc = FreeCAD.newDocument()
# ... build geometry using args.chord and args.span ...
shape.exportStep(args.output)
```

### Node declaration

```toml
[[nodes]]
id       = "cad"
stage    = "cad"
backend  = "freecad_backend"
produces = ["geometry/wing.step"]
```

---

## CalculiX

[CalculiX](http://www.dhondt.de) is an open-source FEA solver.

### Install

```bash
apt install calculix-ccx
```

Verify: `which ccx`

### Command template

```toml
[backends.calculix_backend]
command = ["ccx", "-i", "structure/model"]
cwd     = "structure/"
timeout = 3600
```

CalculiX reads `.inp` files; the `-i` flag specifies the base name without extension.

### Node declaration

```toml
[[nodes]]
id         = "fea_solve"
stage      = "solve"
backend    = "calculix_backend"
depends_on = ["mesh"]
consumes   = ["structure/model.inp"]
produces   = ["structure/model.frd", "structure/model.dat"]
```

---

## ParaView

[ParaView](https://www.paraview.org) is an open-source data analysis and visualisation tool.

### Install

```bash
apt install paraview
```

Verify: `which pvpython`

### Command template — batch processing with pvpython

```toml
[backends.paraview_backend]
command = [
  "pvpython", "scripts/post_process.py",
  "--input",  "solve/flow.vtk",
  "--output", "post/images/",
  "--format", "{post.image_format}"
]
```

### Command template — running a ParaView state file

```toml
[backends.paraview_backend]
command = [
  "pvbatch", "--use-offscreen-rendering",
  "scripts/pipeline.pvsm"
]
env = {DISPLAY = ""}
```

### Node declaration

```toml
[[nodes]]
id         = "post"
stage      = "post"
backend    = "paraview_backend"
depends_on = ["solve"]
consumes   = ["solve/flow.vtk"]
produces   = ["post/images/pressure.png", "post/report.csv"]
```

---

## preCICE (FSI/CHT coupling middleware)

[preCICE](https://precice.org) is a coupling library for multi-physics simulations.
CFDLab uses it for the FSI/CHT loop: preCICE transfers data between solvers and
writes the coupling residual; CFDLab reads the residual and decides when to stop.

### Install

Follow https://precice.org/installation-overview.html

### Project file for FSI with SU2 + CalculiX

```toml
[parameters.coupling]
max_iter  = 50
threshold = 1e-4

[backends.fluid_backend]
command = ["SU2_CFD", "fluid.cfg"]
cwd     = "fluid/"
timeout = 1800

[backends.structure_backend]
command = ["ccx_preCICE", "-i", "structure/model", "-precice-participant", "Calculix"]
cwd     = "structure/"
timeout = 1800

[[nodes]]
id      = "fluid_solve"
stage   = "solve"
backend = "fluid_backend"
produces = ["fluid/surface_deformation.dat"]

[[nodes]]
id         = "structure_solve"
stage      = "solve"
backend    = "structure_backend"
depends_on = ["fluid_solve"]
produces   = ["coupling/residual.dat"]

[[loops]]
group     = "fsi_coupling"
stop_file = "coupling/residual.dat"
threshold = 1e-4
mode      = "fsi"
max_iter  = 50
```

```
cfdlab> loop fsi_coupling
```

---

## Troubleshooting

**Program not found after install**

```
[mesh] gmsh_backend -> gmsh (NOT FOUND)
```

Add the program's `bin/` directory to PATH before starting CFDLab:

```bash
export PATH=$PATH:/usr/local/gmsh/bin
cfdlab-orchestrator project.toml
```

Or use the full executable path in `command`:

```toml
[backends.gmsh_backend]
command = ["/usr/local/gmsh/bin/gmsh", ...]
```

**Stage fails immediately with non-zero exit**

Check the log:

```bash
cat logs/mesh.err.log
```

**OpenFOAM: command not found after source**

Source the OpenFOAM environment in the same shell that runs CFDLab:

```bash
source /opt/openfoam11/etc/bashrc && cfdlab-orchestrator project.toml
```

→ See [Troubleshooting](troubleshooting.md) for more.
