# CLI reference

## Starting the orchestrator

```bash
cfdlab-orchestrator project.toml
```

Opens an interactive session. The project file is loaded and the hot-reload
watcher starts watching `project.toml` for changes.

### Non-interactive mode

Run a single command without entering the interactive session:

```bash
cfdlab-orchestrator project.toml --run
cfdlab-orchestrator project.toml --resume
cfdlab-orchestrator project.toml --doctor
cfdlab-orchestrator project.toml --sweep
cfdlab-orchestrator project.toml --converge
cfdlab-orchestrator project.toml --optimize
cfdlab-orchestrator project.toml --loop fsi_group
```

These flags run the corresponding command and exit.
Useful for scripting (CI pipelines, shell scripts).

---

## Interactive commands

All commands are entered at the `cfdlab>` prompt.

---

### `run`

Runs the full pipeline in dependency order, or a subset of stages.

```
cfdlab> run
cfdlab> run -j 4
cfdlab> run mesh solve
cfdlab> run -j 4 mesh solve
```

| Option | Description |
|---|---|
| `-j N` | Run up to N stages concurrently. Default: 1 (sequential). |
| `[stages…]` | Optional list of stage names (`cad`, `mesh`, `solve`, `post`). Only nodes in the listed stages are run. |

**What it does:**

1. Builds the dependency graph from `project.toml`.
2. Resolves execution waves (groups of nodes with no inter-dependencies).
3. Runs each wave, respecting the `-j` concurrency limit.
4. Checks artifact contracts: any stage that exits 0 without writing its declared output is failed.
5. Streams stdout/stderr to `logs/<stage>.out.log` and `logs/<stage>.err.log`.
6. Records state in `.cfdlab/state.json`.

**Example output:**

```
[cad]   geometry/wing.step   ✓  1.2s
[mesh]  mesh/wing.su2         ✓  8.4s
[solve] solve/flow.dat        ✓  124.3s
[post]  post/report.csv       ✓  2.1s
```

---

### `resume`

Continues an interrupted run, skipping stages whose outputs are up to date.

```
cfdlab> resume
cfdlab> resume -j 4
```

| Option | Description |
|---|---|
| `-j N` | Concurrency limit. Default: 1. |

**How staleness is determined:**

A stage is considered up to date if:
1. It is recorded as successfully completed in `.cfdlab/state.json`, **and**
2. Every file it produced matches its recorded SHA-256 digest.

If either condition fails, the stage is re-run along with all downstream stages.

**Example output:**

```
[cad]   skipped (up to date)
[mesh]  skipped (up to date)
[solve] resuming...           ✓  124.3s
[post]  post/report.csv       ✓  2.1s
```

---

### `set`

Changes a parameter value and re-runs affected stages immediately.

```
cfdlab> set mesh.size 0.005
cfdlab> set solve.mach 0.5
cfdlab> set geometry.chord 250 mm
```

| Argument | Description |
|---|---|
| `path` | Parameter path in `group.name` format. |
| `value` | New value. May be a number or string. |
| `unit` | Optional unit suffix for unit conversion. Requires the parameter to be declared in `[units]`. |

**What it does:**

1. Parses the value and converts units if specified.
2. Validates the value against the declared range in `[units]` (if any).
3. Updates the parameter in memory. `project.toml` is not modified.
4. Identifies nodes whose stage matches the parameter's group.
5. Identifies all transitive dependents of those nodes.
6. Re-runs the affected nodes.

**Example:**

```
cfdlab> set mesh.size 0.005
[hot-reload] mesh.size changed: 0.01 → 0.005
[mesh]  mesh/wing.su2    ✓  12.1s
[solve] solve/flow.dat   ✓  124.3s
[post]  post/report.csv  ✓  2.1s
```

---

### `doctor`

Verifies that every program declared in `[backends]` is reachable.

```
cfdlab> doctor
```

For each backend, `doctor` resolves the first element of `command` using PATH lookup.
It reports whether the program is found and where it is located.

**Example output — all OK:**

```
[cad]   freecad_backend   -> FreeCADCmd (ok: /usr/bin/FreeCADCmd)
[mesh]  gmsh_backend      -> gmsh       (ok: /usr/local/bin/gmsh)
[solve] su2_backend       -> SU2_CFD    (ok: /opt/su2/bin/SU2_CFD)
```

**Example output — missing program:**

```
[mesh]  gmsh_backend -> gmsh (NOT FOUND)
  gmsh is not on PATH. Add /path/to/gmsh/bin to PATH, or use the full
  path as the first element of the command array.
```

`doctor` does not run any program. It only checks for reachability.

---

### `loop`

Runs an iterative coupling loop defined by `[[loops]]` in the project file.

```
cfdlab> loop fsi_group
```

| Argument | Description |
|---|---|
| `group` | The group identifier from a `[[loops]]` entry. |

**What it does:**

1. Runs the nodes in the loop group.
2. Reads the number from `stop_file`.
3. Stops if the number is ≤ `threshold` or if `max_iter` is reached.
4. Otherwise, runs the group again.

CFDLab does not compute coupling residuals. The coupling tool (preCICE, ANSYS
System Coupling) writes the residual; CFDLab reads it.

---

### `sweep`

Runs a parametric study defined by `[study]` in the project file.

```
cfdlab> sweep
```

For each parameter combination in `[study].values`:
1. Sets the parameters.
2. Runs the full pipeline in a dedicated subdirectory.
3. Collects the results into a CSV file.

Requires `[study]` to be declared in `project.toml`.
See [Configuration reference](configuration.md#study) for the schema.

---

### `converge`

Runs a grid convergence study defined by `[refinement]` in the project file.

```
cfdlab> converge
```

1. Runs the pipeline for each mesh size in `[refinement].grids`.
2. Reads the metric file after each run.
3. Computes the Roache Grid Convergence Index (GCI).
4. Writes a report to `[refinement].output`.

Requires `[refinement]` to be declared in `project.toml`.
See [Configuration reference](configuration.md#refinement) for the schema.

---

### `optimize`

Runs a closed-loop optimization defined by `[optimize]` in the project file.

```
cfdlab> optimize
```

1. Proposes a parameter combination using the declared algorithm.
2. Runs the full pipeline.
3. Reads the objective value from `[optimize].objective`.
4. Updates the optimizer with the result.
5. Repeats until convergence or `max_iter`.

Requires `[optimize]` to be declared in `project.toml`.
See [Configuration reference](configuration.md#optimize) for the schema.

---

### `exit` / `quit`

Exits the interactive session.

```
cfdlab> exit
cfdlab> quit
```

---

## Non-interactive flags summary

| Flag | Equivalent to | Description |
|---|---|---|
| `--run` | `run` | Run the full pipeline and exit |
| `--resume` | `resume` | Resume an interrupted run and exit |
| `--doctor` | `doctor` | Check all programs are reachable and exit |
| `--sweep` | `sweep` | Run parametric sweep and exit |
| `--converge` | `converge` | Run grid convergence study and exit |
| `--optimize` | `optimize` | Run optimization loop and exit |
| `--loop GROUP` | `loop GROUP` | Run named coupling loop and exit |

---

## Logs

All stage output is streamed to `logs/` in real time:

```
logs/
├── <stage>.out.log    # stdout
└── <stage>.err.log    # stderr
```

Follow a running solve:

```bash
tail -f logs/solve.out.log
```

---

## Exit codes

| Code | Meaning |
|---|---|
| 0 | All stages completed successfully |
| 1 | One or more stages failed |
| 2 | Configuration error (invalid project.toml) |
| 3 | A declared program was not found |
