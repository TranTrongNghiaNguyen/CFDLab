# Project layout

## Recommended directory structure

A CFDLab project is a directory containing a `project.toml` file and the
geometry, mesh, and configuration files your CAE programs need.

```
my-project/
├── project.toml          # CFDLab project file — parameters, backends, nodes
├── geometry/
│   └── wing.step         # CAD file (exported by FreeCAD/NX/SOLIDWORKS)
├── mesh/
│   └── wing.su2          # mesh file produced by Gmsh
├── solve/
│   ├── euler.cfg         # solver configuration (written by you)
│   └── flow.dat          # solver output (produced by SU2_CFD)
├── post/
│   └── report.csv        # post-processing output
├── logs/
│   ├── cad.out.log       # stdout captured from the CAD stage
│   ├── mesh.out.log      # stdout captured from the mesh stage
│   └── solve.out.log     # stdout captured from the solve stage
└── .cfdlab/
    ├── state.json        # run state — used by `resume`
    └── artifacts.json    # artifact digests — used for staleness detection
```

CFDLab creates `logs/` and `.cfdlab/` automatically on first run.
Everything else (geometry, mesh files, solver configs) is yours to manage.

---

## The project file

`project.toml` is the single file CFDLab reads.
It contains parameters, backend declarations, and the workflow definition.

A minimal project file:

```toml
[parameters.mesh]
size = 0.01

[workflow]
mesh = "gmsh_backend"

[backends.gmsh_backend]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]
```

A project file with explicit node declarations (full control):

```toml
[parameters.mesh]
size = 0.01

[backends.gmsh_backend]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]

[[nodes]]
id         = "mesh"
stage      = "mesh"
backend    = "gmsh_backend"
produces   = ["mesh/wing.su2"]
```

See [Configuration reference](configuration.md) for the complete schema.

---

## Workflow section vs nodes section

There are two ways to declare stages in `project.toml`:

**`[workflow]` (simple form)**

Maps a stage name to a backend name. CFDLab infers the dependency order
from the stage names: `cad` runs before `mesh`, `mesh` before `solve`, `solve` before `post`.

```toml
[workflow]
cad   = "freecad_backend"
mesh  = "gmsh_backend"
solve = "su2_backend"
```

**`[[nodes]]` (full form)**

Declares individual nodes with explicit dependency edges, file contracts,
and stage assignments. Use this when you need more than one node per stage,
or when the dependency order is not the standard CAD→mesh→solve sequence.

```toml
[[nodes]]
id         = "coarse_mesh"
stage      = "mesh"
backend    = "gmsh_coarse"
produces   = ["mesh/coarse.su2"]

[[nodes]]
id         = "fine_mesh"
stage      = "mesh"
backend    = "gmsh_fine"
produces   = ["mesh/fine.su2"]

[[nodes]]
id         = "solve_coarse"
stage      = "solve"
backend    = "su2_backend"
depends_on = ["coarse_mesh"]
consumes   = ["mesh/coarse.su2"]
produces   = ["results/coarse/flow.dat"]
```

You can mix both styles in one file: `[workflow]` for the standard linear chain,
plus `[[nodes]]` for any additional branching.

---

## Logs

Every stage writes its stdout and stderr to `logs/` as the process runs:

```
logs/
├── cad.out.log
├── cad.err.log
├── mesh.out.log
├── mesh.err.log
├── solve.out.log
└── solve.err.log
```

Follow a running solve:

```bash
tail -f logs/solve.out.log
```

---

## State files

CFDLab stores run state in `.cfdlab/`:

- `state.json` — which nodes finished successfully and their artifact digests.
  Used by `resume` to skip already-completed stages.
- `artifacts.json` — SHA-256 digests of produced files.
  Used for staleness detection: if a file on disk matches its recorded digest,
  the node that produced it is considered up to date.

These files are managed entirely by CFDLab. Do not edit them by hand.
You can safely delete them to force a full re-run from scratch.

---

## Multiple projects in one repository

If you have several related cases, give each its own subdirectory:

```
cases/
├── baseline/
│   └── project.toml
├── refined_mesh/
│   └── project.toml
└── high_mach/
    └── project.toml
```

Start the orchestrator from the case directory:

```bash
cd cases/baseline
cfdlab-orchestrator project.toml
```

---

## Next steps

→ [Workflow guide](workflow.md) — how parameters, the dependency graph, hot-reload, and resume work.
