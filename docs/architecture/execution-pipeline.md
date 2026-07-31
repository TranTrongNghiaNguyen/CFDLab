# Execution pipeline

This document describes the end-to-end data flow from a user command at the
`cfdlab>` prompt to a subprocess completing and its state being recorded.

---

## Overview

```
cfdlab> run -j 4

     CLI (_run)
          │
          ▼
     Config loader
     reads project.toml → ProjectConfig
          │
          ▼
     WorkflowGraph
     builds DAG → execution_waves()
          │
          ▼
     ┌────────────────────────────────────────────────────┐
     │  For each wave:                                    │
     │                                                    │
     │  Scheduler (run_wave with -j 4)                   │
     │  ┌───────────────┐  ┌───────────────┐             │
     │  │ Node A        │  │ Node B        │  (parallel) │
     │  │               │  │               │             │
     │  │ Engine._run_  │  │ Engine._run_  │             │
     │  │ node()        │  │ node()        │             │
     │  └───────┬───────┘  └───────┬───────┘             │
     │          │                  │                      │
     └──────────┼──────────────────┼──────────────────────┘
                │
                ▼
     For each node in wave:

     1. Artifact.check_consumes()
        → fail if any consumed file is missing

     2. Engine._resolve_command()
        → substitute {group.name} placeholders → argv

     3. SubprocessExecutor.run(argv, cwd, env, timeout)
        → streams stdout → logs/<stage>.out.log
        → streams stderr → logs/<stage>.err.log
        → waits for exit

     4. Check exit code
        → non-zero: record FAILED

     5. Artifact.check_produces()
        → any missing file: record FAILED

     6. Artifact.record_digests()
        → SHA-256 each produced file
        → write to .cfdlab/artifacts.json

     7. State.record_success(node_id)
        → write to .cfdlab/state.json
```

---

## Parameter resolution

Before a node's process is launched, every `{group.name}` placeholder in the
`command` array is replaced with the current parameter value.

```python
def _resolve_command(self, backend_config, parameters):
    return [
        token.format_map(FlattenedParams(parameters))
        for token in backend_config.command
    ]
```

`FlattenedParams` implements `__getitem__` to resolve `"mesh.size"` from
`parameters["mesh"]["size"]`. Format specs (`:.4f`, `:e`) are applied by
Python's `str.format_map` using the resolved value.

The resolved command is an exact argument vector. It is passed to
`subprocess.Popen(cmd, shell=False)`. No shell is involved.

---

## Process execution

`SubprocessExecutor` wraps `subprocess.Popen`:

```python
process = Popen(
    argv,
    cwd=cwd,
    env=merged_env,
    stdout=PIPE,
    stderr=PIPE,
)
```

stdout and stderr are streamed line-by-line to:
- `logs/<stage>.out.log`
- `logs/<stage>.err.log`

Both streams are also available in memory for the engine to inspect after
the process exits (e.g. to parse a metric from the solver's output).

If `timeout` is set in the backend declaration, `process.wait(timeout=N)` is
used. On timeout, `process.kill()` is called and the node is recorded as failed.

---

## State recording

After each node, the state file `.cfdlab/state.json` is updated:

```json
{
  "nodes": {
    "cad":  {"status": "success", "timestamp": "2026-07-31T10:00:01Z"},
    "mesh": {"status": "success", "timestamp": "2026-07-31T10:00:09Z"},
    "solve": {"status": "running", "timestamp": "2026-07-31T10:00:10Z"}
  }
}
```

State is written after each individual node completes (not at the end of the
entire run). If the process crashes mid-run, the state file contains the status
of every node that completed before the crash. `resume` uses this to skip them.

---

## Hot-reload path

The hot-reload path (save `project.toml` while the session is open) follows
the same pipeline, but triggered by the watcher thread rather than a prompt command:

```
Watch thread detects mtime change
     │
     ▼
Reload project.toml → new ProjectConfig
     │
     ▼
Diff: which parameters changed?
     │
     ▼
WorkflowGraph.affected_by_parameter(changed_params)
     │
     ▼
Engine.run(affected_nodes)          ← same pipeline as `run`
```

The session survives a syntax error in the saved file. If parsing fails,
the watcher reports the error and continues with the previous configuration.

---

## `set` path

`set mesh.size 0.005` at the prompt:

```
CLI._entered_value()
     │
     ├── Unit conversion (if [units] declares a unit for this param)
     ├── Range check (if [units] declares a range)
     ├── Update ProjectConfig.parameters["mesh"]["size"] = 0.005
     │
     ▼
WorkflowGraph.affected_by_parameter("mesh.size")
     │
     ▼
Engine.run(affected_nodes)          ← same pipeline as `run`
```

`project.toml` is NOT modified. The in-memory state changes; the file on disk
is unchanged. The next session started from the same project file will use the
original values from `project.toml`.
