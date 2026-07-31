# Code reference

This document collects reusable patterns for working with CFDLab.
Each section is a self-contained snippet you can copy and adapt.

---

## Project file patterns

### Minimal single-stage project

```toml
[parameters.solve]
mach = 0.3

[workflow]
solve = "su2_backend"

[backends.su2_backend]
command = ["SU2_CFD", "euler.cfg"]
cwd     = "solve/"
```

### Standard four-stage pipeline

```toml
[parameters.geometry]
chord = 1.0

[parameters.mesh]
size = 0.01

[parameters.solve]
mach  = 0.3
alpha = 3.0

[parameters.post]
format = "png"

[workflow]
cad   = "freecad_backend"
mesh  = "gmsh_backend"
solve = "su2_backend"
post  = "paraview_backend"

[backends.freecad_backend]
command = ["FreeCADCmd", "scripts/build.py", "--chord", "{geometry.chord}"]

[backends.gmsh_backend]
command = ["gmsh", "geometry/wing.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh/wing.su2"]

[backends.su2_backend]
command  = ["SU2_CFD", "euler.cfg"]
cwd      = "solve/"
timeout  = 3600

[backends.paraview_backend]
command = ["pvpython", "scripts/post.py", "--format", "{post.format}"]
```

### Multi-node pipeline with explicit dependencies

```toml
[[nodes]]
id       = "cad"
stage    = "cad"
backend  = "freecad_backend"
produces = ["geometry/wing.step"]

[[nodes]]
id         = "coarse_mesh"
stage      = "mesh"
backend    = "gmsh_coarse"
depends_on = ["cad"]
consumes   = ["geometry/wing.step"]
produces   = ["mesh/coarse.su2"]

[[nodes]]
id         = "fine_mesh"
stage      = "mesh"
backend    = "gmsh_fine"
depends_on = ["cad"]
consumes   = ["geometry/wing.step"]
produces   = ["mesh/fine.su2"]

[[nodes]]
id         = "solve_coarse"
stage      = "solve"
backend    = "su2_backend"
depends_on = ["coarse_mesh"]
consumes   = ["mesh/coarse.su2"]
produces   = ["results/coarse/flow.dat"]

[[nodes]]
id         = "solve_fine"
stage      = "solve"
backend    = "su2_backend"
depends_on = ["fine_mesh"]
consumes   = ["mesh/fine.su2"]
produces   = ["results/fine/flow.dat"]
```

Run both mesh and solve branches in parallel:

```
cfdlab> run -j 4
```

---

### Units declaration

```toml
[units]
geometry.chord = {unit = "m",   range = [0.1, 10.0]}
geometry.span  = {unit = "m",   range = [0.5, 50.0]}
solve.mach     = {unit = "",    range = [0.01, 0.99]}
solve.alpha    = {unit = "deg", range = [-20.0, 20.0]}
mesh.size      = {unit = "m",   range = [0.0001, 1.0]}
```

Subsonic Mach guard:

```
cfdlab> set solve.mach 1.2
ERROR: solve.mach = 1.2 is outside the declared range [0.01, 0.99]
```

---

### FSI coupling loop

```toml
[parameters.fluid]
mach  = 0.3
alpha = 3.0

[parameters.structure]
load = 1e5

[backends.fluid_backend]
command  = ["SU2_CFD", "fluid.cfg"]
cwd      = "fluid/"
timeout  = 1800

[backends.structure_backend]
command  = ["ccx", "-i", "structure/model"]
cwd      = "structure/"
timeout  = 1800

[[nodes]]
id       = "fluid_solve"
stage    = "solve"
backend  = "fluid_backend"
produces = ["fluid/surface_forces.dat"]

[[nodes]]
id         = "structure_solve"
stage      = "solve"
backend    = "structure_backend"
depends_on = ["fluid_solve"]
produces   = ["coupling/residual.dat", "structure/displacement.dat"]

[[loops]]
group     = "fsi"
stop_file = "coupling/residual.dat"
threshold = 1e-5
mode      = "fsi"
max_iter  = 100
```

```
cfdlab> loop fsi
```

---

### Parametric sweep

```toml
[study]
parameters = ["solve.mach", "solve.alpha"]
values = [
  [0.3, 0.0], [0.3, 3.0], [0.3, 6.0],
  [0.5, 0.0], [0.5, 3.0], [0.5, 6.0],
  [0.7, 0.0], [0.7, 3.0], [0.7, 6.0],
]
output = "sweep/polar_results.csv"
```

```
cfdlab> sweep
```

### Grid convergence (Roache GCI)

```toml
[refinement]
parameter = "mesh.size"
grids     = [0.04, 0.02, 0.01, 0.005]
metric    = "solve/cl.dat"
output    = "convergence/gci_report.txt"
```

```
cfdlab> converge
```

### Optimization

```toml
[optimize]
objective  = "solve/drag.dat"
minimize   = true
parameters = ["solve.alpha", "geometry.chord"]
bounds     = [[-5.0, 15.0], [0.5, 2.0]]
algorithm  = "nelder-mead"
max_iter   = 200
```

```
cfdlab> optimize
```

---

## Scripting patterns

### Passing parameters through environment variables

When a program cannot accept command-line arguments, use `env`:

```toml
[backends.legacy_solver_backend]
command = ["/opt/legacy/solver"]
cwd     = "solve/"
env = {
  MACH_NUMBER = "{solve.mach:.6f}",
  ANGLE_OF_ATTACK = "{solve.alpha:.4f}",
  MESH_FILE = "mesh/wing.su2"
}
```

### Writing a config file from a template

```python
# scripts/write_config.py
import argparse
import pathlib

TEMPLATE = """\
MACH_NUMBER = {mach}
AOA = {alpha}
MESH_FILENAME = {mesh}
SOLUTION_FILENAME = flow.dat
"""

parser = argparse.ArgumentParser()
parser.add_argument("--mach")
parser.add_argument("--alpha")
parser.add_argument("--mesh")
parser.add_argument("--output")
args = parser.parse_args()

pathlib.Path(args.output).write_text(
    TEMPLATE.format(mach=args.mach, alpha=args.alpha, mesh=args.mesh)
)
```

```toml
[backends.write_cfg_backend]
command = [
  "python", "scripts/write_config.py",
  "--mach",   "{solve.mach}",
  "--alpha",  "{solve.alpha}",
  "--mesh",   "mesh/wing.su2",
  "--output", "solve/euler.cfg"
]
```

### Extracting a scalar result from solver output

Many solvers write results as multi-line text files. Write a small extraction
script and use it as a post-processing node:

```python
# scripts/extract_cl.py
import re, argparse, pathlib

parser = argparse.ArgumentParser()
parser.add_argument("--input")
parser.add_argument("--output")
args = parser.parse_args()

text = pathlib.Path(args.input).read_text()
match = re.search(r"CL\s*=\s*([0-9eE+\-.]+)", text)
if not match:
    raise SystemExit("CL not found in solver output")
pathlib.Path(args.output).write_text(match.group(1))
```

```toml
[backends.extract_backend]
command = [
  "python", "scripts/extract_cl.py",
  "--input",  "solve/history.dat",
  "--output", "solve/cl.dat"
]

[[nodes]]
id         = "extract_cl"
stage      = "post"
backend    = "extract_backend"
depends_on = ["solve"]
consumes   = ["solve/history.dat"]
produces   = ["solve/cl.dat"]
```

---

## Non-interactive / CI usage

Run the full pipeline without entering the interactive session:

```bash
cfdlab-orchestrator project.toml --run
```

Exit code is 0 if all stages succeeded, 1 if any failed.

In a CI script (GitHub Actions, GitLab CI):

```yaml
# .github/workflows/simulation.yml
- name: Run simulation
  run: cfdlab-orchestrator project.toml --run
```

Resume after a timeout:

```bash
cfdlab-orchestrator project.toml --resume
```

Run a parametric sweep:

```bash
cfdlab-orchestrator project.toml --sweep
```

---

## Format specifiers in command templates

| Specifier | Example | Output |
|---|---|---|
| (none) | `{mesh.size}` | `0.01` |
| `.4f` | `{mesh.size:.4f}` | `0.0100` |
| `.2e` | `{solve.mach:.2e}` | `3.00e-01` |
| `g` | `{mesh.size:g}` | `0.01` |
| `d` | `{mesh.layers:d}` | `20` |
| `s` | `{post.format:s}` | `vtk` |

All standard Python format mini-language specifiers work.
