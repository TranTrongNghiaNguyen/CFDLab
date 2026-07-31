# Architecture overview

## Philosophy

CFDLab is a **CAE orchestration platform**, not a CAE solver.
It does not draw geometry, generate meshes, or solve equations.
Its job is to coordinate the external programs that do those things.

The design is shaped by one constraint: the list of supported programs must be
open-ended. Adding or removing a tool must not require changes to CFDLab source code.

This is achieved by representing every external program as a **command template**
in a user-editable project file. CFDLab substitutes parameter values into the
template, launches the process, and waits for it to exit. The internal logic is
identical for Gmsh, SU2, OpenFOAM, Fluent, Abaqus, or any other program.

---

## System components

```
project.toml
     │
     ▼
┌────────────────────────────────────────────────────────────────┐
│  Config loader (config.py)                                     │
│  Parses project.toml → ProjectConfig                          │
│  Validates schema, raises ProjectConfigurationError on error  │
└─────────────────────────────┬──────────────────────────────────┘
                              │  ProjectConfig
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Workflow graph (graph.py)                                      │
│  Builds DAG from [[nodes]] declarations                        │
│  Topological sort → execution waves                            │
│  dependents_of(), affected_by_parameter()                      │
└─────────────────┬───────────────────────────────────────────────┘
                  │  execution waves
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│  Engine (engine.py)                                             │
│  Orchestrates a single run                                     │
│  Resolves parameter placeholders in command templates          │
│  Launches processes via SubprocessExecutor                     │
│  Enforces artifact contracts                                   │
│  Records state after each node completes                       │
└──────┬──────────────┬──────────────────────────────────────────┘
       │              │
       ▼              ▼
┌──────────────┐  ┌──────────────────────────────────┐
│ Scheduler    │  │  Artifacts (artifacts.py)         │
│ (scheduler.py│  │  Digest tracking (SHA-256)        │
│ parallel -j) │  │  Staleness detection              │
└──────────────┘  │  Contract enforcement             │
                  └──────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────────┐
│  State (state.py)                                                │
│  Persists run state to .cfdlab/state.json                       │
│  Used by resume to skip up-to-date nodes                        │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│  Watch (watch.py)                                                │
│  Polls project.toml modification time                           │
│  On change: reloads config, identifies affected nodes, re-runs  │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│  CLI / REPL (cli.py)                                             │
│  argparse entry point: cfdlab-orchestrator project.toml         │
│  Interactive prompt: cfdlab>                                    │
│  Dispatches commands to engine, study, loops, optimize          │
└──────────────────────────────────────────────────────────────────┘
```

---

## Module map

| Module | File | Responsibility |
|---|---|---|
| Config loader | `config.py` | Parse `project.toml`, validate schema |
| Workflow graph | `graph.py` | Build and query the dependency DAG |
| Engine | `engine.py` | Orchestrate a single run of the pipeline |
| Scheduler | `scheduler.py` | Run nodes concurrently up to `-j N` |
| Artifacts | `artifacts.py` | Track file digests, enforce contracts |
| State | `state.py` | Persist run state for resume |
| File watcher | `watch.py` | Hot-reload on project file changes |
| Loops | `loops.py` | Iterative coupling (FSI, CHT, transient) |
| Study | `study.py` | Parametric sweep |
| Convergence | `convergence.py` | Roache GCI grid convergence |
| Optimizer | `optimize.py` | Closed-loop design search |
| Backend registry | `backend.py` | Resolve backend names to command templates |
| CLI / REPL | `cli.py` | Entry point, interactive session |
| Workspace | `workspace.py` | Manage per-run directory layout |
| Catalog | `catalog.py` | Backend preset templates |
| Capabilities | `capabilities.py` | Detect available programs at runtime |
| Templates | `templates.py` | Built-in project file templates |
| Plan | `plan.py` | Dry-run: show what would execute |
| Serialize | `serialize.py` | JSON serialisation helpers |
| Results | `results.py` | Collect and format stage results |
| Streaming | `aero.py` | Aerospace-specific utilities |

---

## Data flow: from `project.toml` to subprocess

```
[parameters.mesh]
size = 0.01

[backends.gmsh_backend]
command = ["gmsh", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]
```

1. **Config loader** reads `project.toml` → `ProjectConfig.parameters["mesh"]["size"] = 0.01`
2. **Graph** builds a node for the mesh stage with `backend = "gmsh_backend"`
3. **Engine** resolves placeholders:
   `["{mesh.size}"]` → `["0.01"]` → argv: `["gmsh", "-clmax", "0.01", "-3", "-o", "mesh.su2"]`
4. **SubprocessExecutor** launches the process: `execvp("gmsh", argv)`
5. stdout/stderr streamed to `logs/mesh.out.log` / `logs/mesh.err.log`
6. Process exits with code 0
7. **Artifacts** verifies `mesh.su2` exists (if declared in `produces`)
8. **State** records the node as complete with output digests

---

## Design principles

**Processes, not APIs.** CFDLab integrates by launching processes, not by
calling solver APIs or using language bindings. This keeps the integration
surface minimal and language-agnostic: any program that runs from a terminal
can be connected.

**Declarative, not imperative.** The project file describes *what* to run and
*what* depends on what. It does not describe *how* to run it. CFDLab derives
the execution order from the declared structure.

**Fail loudly.** Silent failures (exit 0 + no output) are caught by artifact
contracts. Configuration errors raise `ProjectConfigurationError` immediately;
they are never silently ignored. Backend constructor errors propagate; they are
not swallowed.

**No shell.** Commands are passed directly to the OS as argument vectors.
A parameter value `"; rm -rf /"` reaches the program as a literal string.
It cannot be interpreted as shell code.

**Lazy resolution.** External programs are not checked at startup. `SU2Solver`
finds its binary on first use, so the object can be constructed on machines
where SU2 is not installed. The error is the same `FileNotFoundError`, but it
appears when the solver is actually called, not at import time.

---

## Further reading

- [Workflow graph](workflow-graph.md) — how the DAG is built and queried
- [Artifacts](artifacts.md) — digest tracking and contract enforcement
- [Backend registry](backend-registry.md) — how backends are declared and resolved
- [Scheduler](scheduler.md) — parallel execution model
- [Execution pipeline](execution-pipeline.md) — end-to-end data flow
