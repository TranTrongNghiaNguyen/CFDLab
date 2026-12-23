# CFDLab

**A terminal-first workflow orchestrator for computational engineering.**

CFDLab connects CAD, meshing, simulation, and post-processing tools into one
reproducible project. You define parameters and declare the programs to run;
CFDLab resolves dependencies, passes parameters to each stage, and re-runs the
work affected by each change.

CFDLab is designed as the conductor, not the engine: Gmsh generates meshes,
SU2 or OpenFOAM solves CFD problems, and ParaView handles visualization.
CFDLab coordinates the workflow, tracks artifacts and state, and keeps
independent tools working from a consistent project file.

---

## What CFDLab does

CFDLab is a CAE orchestration platform responsible for:

- **Workflow orchestration** — a directed acyclic graph of stages (CAD → mesh → solve → post), run in dependency order
- **Pipeline management** — re-runs only the nodes downstream of a changed parameter or file
- **Artifact management** — tracks which files each stage produces and consumes; a stage that exits 0 without writing its declared output is recorded as failed
- **Backend management** — every external program is declared as a command template; no CFDLab source changes are needed to add or remove a tool
- **Scheduler** — independent nodes in the same graph wave run concurrently (`run -j N`)
- **Study management** — parametric sweeps, iterative coupling loops (FSI, CHT, transient), grid convergence (Roache GCI), and closed-loop optimization
- **Hot-reload** — saving the project file re-runs the affected stages automatically

CFDLab does **not** replace:

| Program | Role |
|---|---|
| SU2, OpenFOAM, Fluent | CFD solvers |
| Abaqus, CalculiX, Ansys Mechanical | FEA solvers |
| Gmsh, ICEM CFD, Pointwise | Mesh generators |
| FreeCAD, NX, SOLIDWORKS | CAD modellers |
| ParaView, Tecplot | Post-processing |

Those programs perform the engineering computation. CFDLab orchestrates them.

---

## Install

```bash
pip install cfdlab                    # orchestrator only — stdlib, no compiled deps
pip install "cfdlab[numerical]"       # + numpy, scipy, pandas
pip install "cfdlab[geometry]"        # + gmsh, meshio, build123d
pip install "cfdlab[visualization]"   # + matplotlib, pyvista
pip install "cfdlab[all]"             # everything
```

Requires Python 3.12 or later, Linux.

---

## Quick start

**1. Write a project file.**

```toml
# project.toml

[parameters.geometry]
chord = 1.0

[parameters.mesh]
size = 0.01

[parameters.solve]
mach = 0.3

[workflow]
cad   = "freecad_backend"
mesh  = "gmsh_backend"
solve = "su2_backend"

[backends.freecad_backend]
command = ["FreeCADCmd", "wing.py", "--chord", "{geometry.chord}"]

[backends.gmsh_backend]
command = ["gmsh", "wing.step", "-clmax", "{mesh.size}", "-3", "-o", "wing.su2"]

[backends.su2_backend]
command = ["SU2_CFD", "euler.cfg"]
```

**2. Start the orchestrator.**

```bash
cfdlab-orchestrator project.toml
```

**3. Use the interactive prompt.**

```
cfdlab> doctor               # check every declared program is on PATH
cfdlab> run                  # CAD → mesh → solve in dependency order
cfdlab> set mesh.size 0.005  # only mesh and solve re-run; CAD is not touched
cfdlab> resume               # continue after a crash; the finished mesh is kept
cfdlab> loop fsi_group       # FSI/CHT coupling until convergence
cfdlab> sweep                # parametric study (requires [study] in project file)
cfdlab> converge             # Roache GCI grid convergence
cfdlab> optimize             # closed-loop design search
```

---

## Architecture overview

```
project.toml
     │
     ▼
┌──────────────┐     parameters + command template
│   Config     │ ──────────────────────────────────────────┐
│   loader     │                                           │
└──────┬───────┘                                           ▼
       │                                        ┌─────────────────────┐
       ▼                                        │  Backend Registry   │
┌──────────────┐  DAG  ┌────────────────────┐   │  (command resolvers)│
│  Workflow    │──────▶│  Dependency Graph  │   └──────────┬──────────┘
│  Graph       │       │  (nodes, waves)    │              │
└──────────────┘       └────────┬───────────┘              │
                                │ execution waves           │
                                ▼                           ▼
                       ┌────────────────┐        ┌──────────────────┐
                       │   Scheduler    │        │  Subprocess      │
                       │  (parallel -j) │───────▶│  executor        │
                       └────────┬───────┘        └──────────────────┘
                                │
                    ┌───────────┼──────────────┐
                    ▼           ▼              ▼
              ┌─────────┐ ┌─────────┐  ┌──────────────┐
              │Artifacts│ │  State  │  │  Streaming   │
              │(digest, │ │(resume) │  │  logs        │
              │ staleness│└─────────┘  └──────────────┘
              └─────────┘
```

CFDLab resolves parameters into exact argument vectors before launching any process.
Nothing is passed through a shell, so parameter values are never interpreted as shell code.

---

## Key capabilities

| Capability | Description |
|---|---|
| Dependency graph | Only the affected nodes and everything downstream re-run when a parameter changes |
| Hot-reload | Saving the project file re-runs the affected stages on a background thread |
| `resume` | Continues an interrupted run from recorded state; finished stages are not re-run |
| `[[loops]]` | Iterative coupling loops for FSI, CHT, or transient time-marching |
| Artifact contracts | A stage that exits 0 without writing its declared output is failed, not silently skipped |
| Units | `set chord 250 mm` reaches a metre-based model as `0.25`; out-of-range values refused before any program starts |
| `sweep` | Parametric DOE, each case in its own directory, results in a CSV |
| `converge` | Grid convergence study using Roache's Grid Convergence Index |
| `optimize` | Closed-loop design search driven by your solver output |
| Streaming logs | Every stage writes stdout/stderr to `logs/` as produced |
| Parallel execution | Independent nodes run concurrently with `run -j N` |
| `doctor` | Pre-flight check that every declared program is found on PATH |

---

## Documentation

| Document | Description |
|---|---|
| [Installation](docs/user-guide/installation.md) | System requirements, install options |
| [Quick start](docs/user-guide/quickstart.md) | Running your first project in five minutes |
| [Project layout](docs/user-guide/project-layout.md) | Directory structure, file conventions |
| [Workflow guide](docs/user-guide/workflow.md) | Parameters, dependency graph, hot-reload, resume |
| [Configuration reference](docs/user-guide/configuration.md) | Every field in `project.toml` |
| [CLI reference](docs/user-guide/cli.md) | Every command, flag, and option |
| [Connecting open-source software](docs/user-guide/connecting-opensource.md) | Gmsh, SU2, OpenFOAM, FreeCAD, CalculiX, ParaView |
| [Connecting commercial software](docs/user-guide/connecting-commercial.md) | ANSYS, Abaqus, NX, SOLIDWORKS, Pointwise, Tecplot |
| [Code reference](docs/user-guide/code-reference.md) | Reusable patterns and snippets |
| [Troubleshooting](docs/user-guide/troubleshooting.md) | Common errors and how to fix them |
| [Architecture](docs/architecture/overview.md) | System design and internals |
| [Developer guide](docs/developer-guide.md) | Contributing, conventions, test strategy |
| [Release guide](docs/release-guide.md) | Full release process |
| [Backend SDK](docs/backend-sdk.md) | Adding support for a new program |

---

## Examples

The `examples/orchestrator/` directory contains ready-to-run project files:

- `project.toml` — demo using `echo`, no CAE software required
- `project.su2.toml` — NACA airfoil with Gmsh + SU2
- `project.openfoam.toml` — external aerodynamics with OpenFOAM
- `project.fsi.toml` — two-way FSI loop (preCICE + SU2 + CalculiX)

---

## Project status

v1.2.0. 2007 automated tests. Python 3.12+. Linux. MIT license.
