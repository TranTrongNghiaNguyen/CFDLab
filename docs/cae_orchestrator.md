# CAE Orchestrator

CFDLab CAE Orchestrator is a terminal-first engineering orchestrator. It does **not** draw CAD, generate mesh, solve CFD, or post-process by itself. Its job is to accept user parameters, choose configured external backends, render safe command argument vectors, run them in dependency order, validate declared artifacts, and hot-reload when parameters or the project file change.

## Core concepts

- **Backend**: an external program command template, for example `FreeCADCmd`, `gmsh`, `SU2_CFD`, OpenFOAM commands, ParaView Python, or a company script.
- **Node**: a graph step delegated to a backend.
- **Artifact**: a file contract between nodes, such as `model.step`, `mesh.su2`, or `solution.dat`.
- **State**: a persistent signature under `.cfdlab/orchestrator-state.json` that lets unchanged nodes be skipped.
- **Hot reload**: the same terminal process can re-read the saved TOML project and re-run dirty graph nodes without restart.

## Terminal usage

```bash
python -m cfdlab.orchestrator examples/orchestrator/project.graph.toml --run
python -m cfdlab.orchestrator examples/orchestrator/project.graph.toml
```

Inside the REPL:

```text
status
backends
graph
artifacts
set geometry.length 2.0
set mesh.size 0.005
run
watch
save
```

## Graph project format

```toml
[parameters.geometry]
length = 1.0

[backends.cad]
command = ["FreeCADCmd", "make_model.py", "--length", "{geometry.length}"]

[[nodes]]
id = "cad"
stage = "cad"
backend = "cad"
produces = ["model.step"]
watches = ["geometry"]
```

A parameter update invalidates matching watched nodes and their dependents. For example, changing `mesh.size` re-runs mesh, solve, and post nodes, but does not re-run CAD unless the graph declares that dependency.

The legacy `[workflow]` format is still supported for simple CAD → mesh → solve → post pipelines.
