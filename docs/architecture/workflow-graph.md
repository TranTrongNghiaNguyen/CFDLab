# Workflow graph

**Source:** `src/cfdlab/orchestrator/graph.py`

---

## Purpose

The workflow graph (`WorkflowGraph`) represents the dependency structure of a
CFDLab project as a directed acyclic graph (DAG). It answers three questions:

1. In what order should nodes run? (topological sort)
2. Which nodes can run concurrently? (execution waves)
3. Which nodes are affected by a change? (impact analysis)

---

## Data model

### WorkflowNode

```python
@dataclass(frozen=True, slots=True)
class WorkflowNode:
    id:          str              # unique identifier
    stage:       Stage            # cad | mesh | solve | post
    backend:     str              # key in [backends]
    depends_on:  tuple[str, ...]  # IDs of prerequisite nodes
    consumes:    tuple[str, ...]  # files this node reads
    produces:    tuple[str, ...]  # files this node writes
    watches:     tuple[str, ...]  # additional files that trigger re-run
    description: str              # human-readable label
```

All fields are immutable. The graph does not mutate nodes after construction.

### Stage

```python
class Stage(str, Enum):
    CAD   = "cad"
    MESH  = "mesh"
    SOLVE = "solve"
    POST  = "post"
```

Stage is the primary axis of impact analysis: when a parameter in group `X`
changes, nodes with `stage = X` are affected.

---

## Construction

`WorkflowGraph` accepts a list of `WorkflowNode` objects and validates them
at construction time:

- Node IDs must be unique.
- Every ID in `depends_on` must refer to an existing node.
- The graph must be acyclic (checked by the topological sort).

```python
graph = WorkflowGraph(nodes)    # raises WorkflowGraphError on invalid input
```

---

## Topological order

```python
order: list[WorkflowNode] = graph.topological_order()
```

Uses Kahn's algorithm (BFS-based). The result is a linear ordering where every
node appears after all its dependencies. The ordering is deterministic for a
given set of nodes.

Raises `WorkflowGraphError` if the graph contains a cycle.

---

## Execution waves

```python
waves: list[list[WorkflowNode]] = graph.execution_waves(node_ids=None)
```

Groups nodes into waves. All nodes within a wave are independent of each other
and can run concurrently. Nodes in wave N must complete before wave N+1 starts.

```
Wave 0: [cad]
Wave 1: [coarse_mesh, fine_mesh]       # both depend on cad; independent of each other
Wave 2: [solve_coarse, solve_fine]     # each depends on its respective mesh
Wave 3: [post]                         # depends on both solves
```

The `node_ids` parameter restricts the traversal to a subset of nodes.
This is used by `run mesh solve` to run only the requested stages.

---

## Impact analysis

### `dependents_of(node_ids)`

Returns the transitive closure of all nodes that depend on the given set.
Used after a parameter change: `affected_by_parameter()` finds the root nodes,
and `dependents_of()` finds everything downstream.

```
node_ids = {"mesh"}
dependents = {"mesh", "solve", "post"}
```

### `affected_by_parameter(path)`

Maps a parameter path (e.g. `"mesh.size"`) to the set of nodes that should
re-run when that parameter changes.

The mapping is:
- Extract the group name from the path (e.g. `"mesh"` from `"mesh.size"`)
- Return all nodes whose `stage` matches the group name as a `Stage` value
- Also return all transitive dependents of those nodes

```
path      = "mesh.size"
group     = "mesh"
stage     = Stage.MESH
roots     = {nodes with stage == Stage.MESH}
affected  = roots ∪ dependents_of(roots)
```

---

## Mermaid diagram

```mermaid
graph TD
    cad --> coarse_mesh
    cad --> fine_mesh
    coarse_mesh --> solve_coarse
    fine_mesh   --> solve_fine
    solve_coarse --> post
    solve_fine   --> post
```

This is the graph for a parallel coarse/fine convergence study.
`cad` and `post` form bottlenecks; the mesh and solve branches are independent.

---

## Error conditions

| Error | When |
|---|---|
| `WorkflowGraphError: duplicate id` | Two nodes have the same `id` |
| `WorkflowGraphError: unknown dependency` | `depends_on` references a non-existent node |
| `WorkflowGraphError: cycle detected` | The topological sort cannot complete |
