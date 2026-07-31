# Artifacts

**Source:** `src/cfdlab/orchestrator/artifacts.py`

---

## Purpose

The artifact system tracks the files produced by each stage of the pipeline.
It serves two functions:

1. **Contract enforcement** — a stage that exits 0 without writing its declared
   output files is recorded as failed.
2. **Staleness detection** — a stage whose inputs have not changed since the last
   run is skipped on the next run.

---

## Artifact contracts

Every `[[nodes]]` entry can declare `produces` and `consumes`:

```toml
[[nodes]]
id       = "mesh"
stage    = "mesh"
backend  = "gmsh_backend"
consumes = ["geometry/wing.step"]
produces = ["mesh/wing.su2"]
```

After the node's process exits:

- If the exit code is non-zero: the node is failed unconditionally.
- If the exit code is 0 but any file in `produces` does not exist: the node is
  recorded as failed with the message `declared output not found: <path>`.
- If the exit code is 0 and all `produces` files exist: the node is recorded as
  successful.

Before the node's process starts:

- If any file in `consumes` does not exist: the node is not started and is
  recorded as failed with the message `missing consumed file: <path>`.

---

## Digest tracking

After a node completes successfully, CFDLab computes the SHA-256 digest of each
file in `produces` and records it in `.cfdlab/artifacts.json`:

```json
{
  "mesh": {
    "mesh/wing.su2": "bd39974ac4215ebd..."
  },
  "solve": {
    "solve/flow.dat": "9b62f8912653c019..."
  }
}
```

On subsequent runs, a node is considered **up to date** if:
1. It is recorded as completed in `.cfdlab/state.json`, **and**
2. Every file in `produces` exists on disk **and** its current SHA-256 digest
   matches the recorded digest.

If either condition fails, the node is re-run.

---

## Staleness propagation

Staleness propagates downstream. If node A is stale, node B (which depends on A)
is also considered stale, even if B's own output files are unchanged.

```
cad (up to date) → mesh (stale: digest mismatch) → solve (stale: upstream stale)
```

In `resume` mode, only the stale node and its dependents are re-run.
In `run` mode, all nodes are re-run regardless of staleness (unless using
`resume` semantics explicitly).

---

## File `artifacts.json`

Location: `.cfdlab/artifacts.json`

Structure:
```json
{
  "<node_id>": {
    "<file_path>": "<sha256_hex>"
  }
}
```

This file is managed entirely by CFDLab. Do not edit it manually.
Deleting it forces all nodes to be treated as stale on the next `resume`.

---

## Why SHA-256 rather than mtime

File modification time is not a reliable staleness indicator:
- Clock skew between nodes in distributed systems
- Files copied from archives (mtime reset to copy time)
- Tools that write files atomically (rename from temp — mtime changes even if
  contents are identical)

SHA-256 is content-based: a file is considered unchanged if and only if its
bytes are identical to the last recorded state.
