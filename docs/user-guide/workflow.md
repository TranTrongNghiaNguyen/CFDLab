# Workflow guide

This guide explains how CFDLab manages the execution lifecycle: parameters, the
dependency graph, hot-reload, resume, and artifact contracts.

---

## Parameters

Parameters are defined in `[parameters.<group>]` tables in `project.toml`.
Each parameter is a key-value pair. Values can be numbers, strings, or booleans.

```toml
[parameters.geometry]
chord  = 1.0
span   = 5.0

[parameters.mesh]
size   = 0.01
layers = 20

[parameters.solve]
mach   = 0.3
alpha  = 5.0
```

Parameters are referenced in backend command templates using `{group.name}`:

```toml
[backends.gmsh_backend]
command = ["gmsh", "wing.step",
           "-clmax", "{mesh.size}",
           "-layers", "{mesh.layers}",
           "-3", "-o", "mesh.su2"]
```

Format specifications work (`{mesh.size:.4f}`, `{solve.mach:e}`).
Commands are passed directly to the operating system — never through a shell.
A parameter value cannot be interpreted as shell code.

### Changing parameters at the prompt

```
cfdlab> set mesh.size 0.005
cfdlab> set solve.alpha 7.0
cfdlab> set geometry.chord 1.2 m     # with unit conversion (requires [units])
```

`set` changes the value in memory and re-runs the affected stages immediately.
It does not modify `project.toml`.

### Units

If you declare units in `[units]`, CFDLab converts values to the canonical unit
before passing them to programs:

```toml
[units]
geometry.chord = {unit = "m", range = [0.1, 10.0]}
```

```
cfdlab> set geometry.chord 250 mm
```

The value `0.25` (metres) reaches the backend. Values outside the declared
range are refused before any program starts.

---

## Dependency graph

CFDLab builds a directed acyclic graph (DAG) from your workflow declaration.
Edges are derived from `depends_on` fields in `[[nodes]]`, or inferred from
the standard stage order (`cad → mesh → solve → post`) when using `[workflow]`.

```
cad ──► mesh ──► solve ──► post
```

When you change `mesh.size`, CFDLab identifies `mesh` and every node downstream
of it (`solve`, `post`), and re-runs only those nodes. The `cad` stage is unchanged
and is not repeated.

### Parallel execution

Independent nodes in the same dependency wave run concurrently:

```
cfdlab> run -j 4
```

```
[coarse_mesh]  ─────────────────────► ✓
[fine_mesh]    ─────────────────────► ✓
                                        │
                                        ▼
[solve_coarse]  ────────────────────► ✓
[solve_fine]    ────────────────────► ✓
```

`-j N` sets the maximum number of concurrent stages.
`-j 1` (the default) runs stages sequentially.

### Running a subset of stages

```
cfdlab> run mesh solve      # run only mesh and solve stages
cfdlab> run solve           # run only the solve stage
```

---

## Artifact contracts

Every node can declare the files it produces and consumes:

```toml
[[nodes]]
id       = "mesh"
stage    = "mesh"
backend  = "gmsh_backend"
consumes = ["geometry/wing.step"]
produces = ["mesh/wing.su2"]
```

CFDLab enforces these contracts:

- If a stage exits 0 but does not write every file it declared in `produces`,
  the stage is recorded as **failed**. This prevents a silent licensing failure
  (the program opens, prints its banner, and exits successfully without doing anything)
  from being silently passed downstream.
- If a consumed file does not exist when the stage tries to run,
  the stage is not started and is recorded as failed.
- Artifact digests (SHA-256) are recorded after each successful run.
  On the next run, a stage is skipped if its inputs have not changed since the last run.

---

## Hot-reload

CFDLab watches `project.toml` for changes while the interactive session is open.
When you save the file (from any editor), the affected stages re-run automatically
in the background.

The watcher detects changes by comparing file modification time.
Syntactically broken saves are reported and the session survives:

```
[hot-reload] project.toml changed
[hot-reload] re-running affected stages: mesh, solve
[mesh]  MESH: size=0.005   ✓  3.2s
[solve] SOLVE: mach=0.3    ✓  45.1s
```

If the saved file has a TOML syntax error:

```
[hot-reload] project.toml changed
[hot-reload] ERROR: configuration error: invalid TOML at line 12
[hot-reload] session continues with the previous configuration
```

---

## Resume

If a run is interrupted (power loss, Ctrl-C, timeout), `resume` continues
from the last recorded state:

```
cfdlab> resume
```

CFDLab checks `.cfdlab/state.json` and skips every stage that:
1. Is recorded as successfully completed, **and**
2. Whose output files match their recorded digests.

If the mesh file was written successfully before the crash, the mesh stage is
not re-run. The solve stage resumes from where the run stopped.

```
[cad]   skipped (up to date)
[mesh]  skipped (up to date)
[solve] resuming...  ✓  45.1s
```

`resume` can also run in parallel:

```
cfdlab> resume -j 4
```

---

## Loops

`[[loops]]` runs a group of nodes repeatedly until a convergence criterion is met.
This is used for two-way FSI, CHT, or transient time-marching.

CFDLab does not compute the coupling residual. A coupling tool (preCICE, ANSYS
System Coupling, MpCCI) writes the residual to a file; CFDLab reads that file and
decides whether to run the group again.

```toml
[[loops]]
group     = "fsi_group"         # nodes in this group are run repeatedly
stop_file = "coupling/residual.dat"
threshold = 1e-4
mode      = "fsi"               # "fsi" or "transient"
max_iter  = 50
```

```
cfdlab> loop fsi_group
```

See [Configuration reference](configuration.md) for the full `[[loops]]` schema.

---

## Studies

### Parametric sweep

```toml
[study]
parameters = ["mesh.size", "solve.alpha"]
values     = [[0.01, 3.0], [0.01, 5.0], [0.005, 3.0], [0.005, 5.0]]
output     = "sweep_results.csv"
```

```
cfdlab> sweep
```

Each combination runs in its own directory. Results are collected in `sweep_results.csv`.

### Grid convergence (Roache GCI)

```toml
[refinement]
parameter = "mesh.size"
grids     = [0.02, 0.01, 0.005]
metric    = "results/cl.dat"
output    = "gci_report.txt"
```

```
cfdlab> converge
```

### Closed-loop optimization

```toml
[optimize]
objective  = "results/drag.dat"
minimize   = true
parameters = ["solve.alpha", "geometry.chord"]
bounds     = [[0.0, 15.0], [0.5, 2.0]]
algorithm  = "nelder-mead"
max_iter   = 100
```

```
cfdlab> optimize
```

---

## Next steps

→ [Configuration reference](configuration.md) — every field in `project.toml`.
→ [CLI reference](cli.md) — every command available at the prompt.
