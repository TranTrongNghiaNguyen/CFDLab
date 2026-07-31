# Configuration reference

This document describes every field in `project.toml`.
The project file uses [TOML](https://toml.io) syntax.

---

## `[parameters.<group>]`

Defines parameters, organised into named groups.

```toml
[parameters.geometry]
chord = 1.0
span  = 5.0

[parameters.mesh]
size   = 0.01
layers = 20
```

| Field | Type | Required | Description |
|---|---|---|---|
| Any key | number, string, bool | no | A parameter value. Referenced in command templates as `{group.name}`. |

Parameters are mutable at runtime with `set group.name value`.
Group names and parameter names may contain letters, digits, and underscores.

---

## `[workflow]`

Maps stage names to backend names. This is the simple form of workflow declaration.
CFDLab infers dependencies from the canonical stage order: `cad → mesh → solve → post`.

```toml
[workflow]
cad   = "freecad_backend"
mesh  = "gmsh_backend"
solve = "su2_backend"
post  = "paraview_backend"
```

| Field | Type | Required | Description |
|---|---|---|---|
| `cad` | string | no | Backend name for the CAD stage |
| `mesh` | string | no | Backend name for the mesh stage |
| `solve` | string | no | Backend name for the solve stage |
| `post` | string | no | Backend name for the post-processing stage |

You do not need to declare all four stages. A project with only `mesh` and `solve` is valid.

`[workflow]` and `[[nodes]]` can coexist in the same file. Use `[workflow]` for
the standard linear chain and `[[nodes]]` for branches or extra nodes.

---

## `[backends.<name>]`

Declares a backend — a command template for an external program.

```toml
[backends.gmsh_backend]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]
cwd     = "mesh/"
env     = {GMSH_NUM_THREADS = "4"}
timeout = 600
```

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `command` | list of strings | **yes** | — | Argument vector for the program. The first element is the executable. Placeholders `{group.name}` are replaced with parameter values before execution. Commands are never passed through a shell. |
| `cwd` | string | no | project directory | Working directory for the process. Relative paths are resolved from the project file location. |
| `env` | table | no | `{}` | Environment variables to set for this process. Merged with the parent environment; existing variables are overridden by entries in this table. |
| `timeout` | integer | no | none | Maximum runtime in seconds. If the process exceeds this, it is killed and the stage is recorded as failed. |

### Placeholder syntax

```toml
command = ["gmsh", "-clmax", "{mesh.size}"]        # plain substitution
command = ["gmsh", "-clmax", "{mesh.size:.4f}"]    # format spec: 4 decimal places
command = ["SU2_CFD", "case.cfg",
           "--mach", "{solve.mach:e}"]              # scientific notation
```

All standard Python format specs work.

### Full executable path

If the program is not on PATH, use the full path:

```toml
[backends.fluent_backend]
command = ["/opt/ansys/v242/fluent/bin/fluent", "3ddp", "-i", "case.jou"]
```

---

## `[[nodes]]`

Declares individual workflow nodes with explicit dependency edges and file contracts.
Use this for multi-node pipelines, branching workflows, or to declare artifact contracts.

Multiple `[[nodes]]` entries form an array.

```toml
[[nodes]]
id         = "mesh"
stage      = "mesh"
backend    = "gmsh_backend"
depends_on = ["cad"]
consumes   = ["geometry/wing.step"]
produces   = ["mesh/wing.su2"]
watches    = ["mesh/wing.step"]
description = "Generate surface mesh from STEP file"
```

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `id` | string | **yes** | — | Unique node identifier. Used in `depends_on` lists and in CLI output. |
| `stage` | string | **yes** | — | Stage category: `"cad"`, `"mesh"`, `"solve"`, or `"post"`. Determines which parameter group triggers re-run. |
| `backend` | string | **yes** | — | Name of the backend to use. Must match a key in `[backends]`. |
| `depends_on` | list of strings | no | `[]` | IDs of nodes that must complete before this node starts. |
| `consumes` | list of strings | no | `[]` | Files this node reads. If any declared file does not exist at run time, the node is not started. |
| `produces` | list of strings | no | `[]` | Files this node must write. If the process exits 0 but a declared file is missing, the node is recorded as failed. |
| `watches` | list of strings | no | `[]` | Additional files that trigger re-run when they change (beyond parameter changes). |
| `description` | string | no | `""` | Human-readable note shown in CLI output. |

---

## `[units]`

Declares the canonical unit and acceptable range for named parameters.

```toml
[units]
geometry.chord = {unit = "m",  range = [0.1, 10.0]}
geometry.span  = {unit = "m",  range = [0.1, 50.0]}
solve.mach     = {unit = "",   range = [0.0, 0.99]}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `unit` | string | **yes** | The canonical unit the backend expects (e.g. `"m"`, `"deg"`, `"Pa"`). Set to `""` for dimensionless quantities. |
| `range` | [min, max] | no | Acceptable value range in the canonical unit. Values outside this range are refused with an error before any program starts. |

When `set` is used with a unit suffix, CFDLab converts the value:

```
cfdlab> set geometry.chord 250 mm    →  0.25 m  reaches the backend
cfdlab> set solve.mach 1.5           →  refused (out of range 0.0–0.99)
```

---

## `[[loops]]`

Declares an iterative loop over a group of nodes.
Used for two-way FSI, CHT, or transient time-marching.

```toml
[[loops]]
group     = "fsi_group"
stop_file = "coupling/residual.dat"
threshold = 1e-4
mode      = "fsi"
max_iter  = 50
```

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `group` | string | **yes** | — | Identifier for this loop. Used as the argument to `loop` at the prompt. |
| `stop_file` | string | **yes** | — | Path to a file written by the coupling tool. CFDLab reads the last number from this file and compares it with `threshold`. |
| `threshold` | number | **yes** | — | Loop stops when the value read from `stop_file` is less than or equal to this. |
| `mode` | string | no | `"fsi"` | `"fsi"` for two-way coupling (interface residual), `"transient"` for time marching (stopping after max steps). |
| `max_iter` | integer | no | 100 | Maximum number of loop iterations. The loop stops after this many iterations even if `threshold` has not been reached. |

---

## `[study]`

Defines a parametric sweep.

```toml
[study]
parameters = ["mesh.size", "solve.alpha"]
values     = [[0.01, 3.0], [0.01, 5.0], [0.005, 3.0]]
output     = "sweep_results.csv"
```

| Field | Type | Required | Description |
|---|---|---|---|
| `parameters` | list of strings | **yes** | Parameter paths to vary (`"group.name"`). |
| `values` | list of lists | **yes** | Each inner list is one combination. Length of each inner list must match `parameters`. |
| `output` | string | no | Name of the CSV file that collects results. |

---

## `[refinement]`

Defines a grid convergence study (Roache GCI).

```toml
[refinement]
parameter = "mesh.size"
grids     = [0.02, 0.01, 0.005]
metric    = "results/cl.dat"
output    = "gci_report.txt"
```

| Field | Type | Required | Description |
|---|---|---|---|
| `parameter` | string | **yes** | The mesh-size parameter to vary. |
| `grids` | list of numbers | **yes** | Three or more mesh sizes in decreasing order (coarse to fine). |
| `metric` | string | **yes** | Path to a file written by the solver that contains a single scalar metric (e.g. lift coefficient). |
| `output` | string | no | Name of the GCI report file. |

---

## `[optimize]`

Defines a closed-loop optimization run.

```toml
[optimize]
objective  = "results/drag.dat"
minimize   = true
parameters = ["solve.alpha", "geometry.chord"]
bounds     = [[0.0, 15.0], [0.5, 2.0]]
algorithm  = "nelder-mead"
max_iter   = 100
```

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `objective` | string | **yes** | — | Path to a file written by the solver that contains the objective value (single number). |
| `minimize` | bool | no | `true` | `true` to minimize the objective, `false` to maximize. |
| `parameters` | list of strings | **yes** | — | Parameters to optimize. |
| `bounds` | list of [min, max] | **yes** | — | Search bounds for each parameter. Must match length of `parameters`. |
| `algorithm` | string | no | `"nelder-mead"` | Optimization algorithm. Supported: `"nelder-mead"`. |
| `max_iter` | integer | no | 100 | Maximum number of solver evaluations. |

---

## Complete example

```toml
# project.toml — full example

[parameters.geometry]
chord = 1.0
span  = 5.0

[parameters.mesh]
size   = 0.01
layers = 20

[parameters.solve]
mach  = 0.3
alpha = 3.0

[units]
geometry.chord = {unit = "m", range = [0.1, 5.0]}
solve.alpha    = {unit = "deg", range = [-15.0, 15.0]}

[workflow]
cad   = "freecad_backend"
mesh  = "gmsh_backend"
solve = "su2_backend"
post  = "paraview_backend"

[backends.freecad_backend]
command = ["FreeCADCmd", "wing.py",
           "--chord", "{geometry.chord:.4f}",
           "--span",  "{geometry.span:.4f}"]

[backends.gmsh_backend]
command = ["gmsh", "wing.step",
           "-clmax", "{mesh.size}",
           "-layers", "{mesh.layers}",
           "-3", "-o", "mesh/wing.su2"]
timeout = 300

[backends.su2_backend]
command = ["SU2_CFD", "euler.cfg"]
cwd     = "solve/"
env     = {OMP_NUM_THREADS = "8"}
timeout = 3600

[backends.paraview_backend]
command = ["pvpython", "post.py", "--format", "{post.format}"]

[[nodes]]
id         = "cad"
stage      = "cad"
backend    = "freecad_backend"
produces   = ["geometry/wing.step"]

[[nodes]]
id         = "mesh"
stage      = "mesh"
backend    = "gmsh_backend"
depends_on = ["cad"]
consumes   = ["geometry/wing.step"]
produces   = ["mesh/wing.su2"]

[[nodes]]
id         = "solve"
stage      = "solve"
backend    = "su2_backend"
depends_on = ["mesh"]
consumes   = ["mesh/wing.su2"]
produces   = ["solve/flow.dat"]

[[nodes]]
id         = "post"
stage      = "post"
backend    = "paraview_backend"
depends_on = ["solve"]
consumes   = ["solve/flow.dat"]
produces   = ["post/report.csv"]
```

---

## Next steps

→ [CLI reference](cli.md) — all interactive commands.
→ [Workflow guide](workflow.md) — how parameters, dependencies, and artifacts work.
