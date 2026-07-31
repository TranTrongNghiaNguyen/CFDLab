# Scheduler

**Source:** `src/cfdlab/orchestrator/scheduler.py`

---

## Purpose

The scheduler runs a set of workflow nodes concurrently, up to a configured
parallelism limit (`-j N`).

---

## Concurrency model

CFDLab's parallelism is at the **wave** level, not the node level.
A wave is a set of nodes that are mutually independent (no edges between them).
All nodes in a wave can run simultaneously.

```
Wave 0: [cad]                          → must complete before Wave 1
Wave 1: [coarse_mesh, fine_mesh]       → both start as soon as cad finishes
Wave 2: [solve_coarse, solve_fine]     → start as soon as their mesh finishes
Wave 3: [post]                         → starts when both solves finish
```

Within a wave, the scheduler runs up to `-j N` nodes concurrently using
`concurrent.futures.ThreadPoolExecutor`.

---

## Thread pool

```python
with ThreadPoolExecutor(max_workers=j) as pool:
    futures = {pool.submit(run_node, node): node for node in wave}
    for future in as_completed(futures):
        result = future.result()
```

Each node runs in a separate thread. The thread calls
`SubprocessExecutor.run()`, which blocks until the process exits.

The main thread collects results as they complete. If any node fails, the
remaining nodes in the wave continue to completion (they are not cancelled).
Wave N+1 does not start if any node in wave N failed.

---

## `-j 1` (default)

With `-j 1`, the scheduler runs one node at a time. This is equivalent to
sequential execution. It is the default because:
- Sequential execution is easier to reason about.
- Most CAE pipelines have few independent nodes per wave.
- Concurrent processes may compete for memory or I/O.

---

## `-j N` guidelines

Use `-j N` when you have independent nodes that can run simultaneously without
resource contention:

```
cfdlab> run -j 4
```

Common cases:
- Multiple mesh refinement levels running in parallel
- Parametric cases where each case is a separate node
- Post-processing that can start while other solves are still running

Do not use high `-j` values if the nodes' programs compete for CPU cores.
For example, running two instances of SU2 each with `OMP_NUM_THREADS=8` on a
16-core machine is more efficient as `-j 1` (8 cores each, serial) than
`-j 2` (16 cores split between two competing processes).

---

## Failure semantics

If a node fails in a wave:
- The other nodes in the same wave continue to completion.
- The wave is recorded as failed.
- The next wave does not start.
- CFDLab reports the failing node(s) and exits the run.

This means that if `coarse_mesh` fails and `fine_mesh` is still running,
`fine_mesh` is allowed to finish (it was already started). But `solve_coarse`
and `solve_fine` do not start.

---

## Implementation note

The scheduler does not use `multiprocessing`. It uses threads.
The external processes are the true unit of parallelism; each thread blocks
on its own `Popen.wait()`. Thread overhead is negligible compared to the
runtime of a mesh generation or CFD solve.
