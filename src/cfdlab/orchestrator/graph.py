"""Workflow graph for terminal-first CAE orchestration.

The graph is the orchestration seam: callers describe engineering work as nodes
that consume artifacts, produce artifacts, depend on earlier nodes, and choose a
backend adapter. CFDLab still performs no CAD/mesh/solve work itself; it only
uses this graph to decide which external command to call and in what order.
"""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Iterable

from .engine import Stage


class WorkflowGraphError(ValueError):
    """Raised when a workflow graph is invalid."""


@dataclass(frozen=True, slots=True)
class WorkflowNode:
    """A runnable unit delegated to an external backend."""

    id: str
    stage: Stage
    backend: str
    depends_on: tuple[str, ...] = field(default_factory=tuple)
    consumes: tuple[str, ...] = field(default_factory=tuple)
    produces: tuple[str, ...] = field(default_factory=tuple)
    watches: tuple[str, ...] = field(default_factory=tuple)
    description: str = ""


class WorkflowGraph:
    """Dependency graph with a small interface for orchestration decisions."""

    def __init__(self, nodes: Iterable[WorkflowNode]) -> None:
        self._nodes = tuple(nodes)
        self._by_id = {node.id: node for node in self._nodes}
        if len(self._by_id) != len(self._nodes):
            raise WorkflowGraphError("Workflow node ids must be unique.")
        for node in self._nodes:
            if not node.id:
                raise WorkflowGraphError("Workflow node id cannot be empty.")
            missing = [dependency for dependency in node.depends_on if dependency not in self._by_id]
            if missing:
                raise WorkflowGraphError(f"Node '{node.id}' depends on unknown node(s): {', '.join(missing)}.")

    @property
    def nodes(self) -> tuple[WorkflowNode, ...]:
        return self._nodes

    def node(self, node_id: str) -> WorkflowNode:
        try:
            return self._by_id[node_id]
        except KeyError as error:
            raise WorkflowGraphError(f"Unknown workflow node '{node_id}'.") from error

    def topological_order(self) -> tuple[WorkflowNode, ...]:
        incoming = {node.id: len(node.depends_on) for node in self._nodes}
        dependents: dict[str, list[str]] = defaultdict(list)
        for node in self._nodes:
            for dependency in node.depends_on:
                dependents[dependency].append(node.id)
        ready = deque(node.id for node in self._nodes if incoming[node.id] == 0)
        ordered: list[WorkflowNode] = []
        while ready:
            node_id = ready.popleft()
            ordered.append(self._by_id[node_id])
            for dependent in dependents[node_id]:
                incoming[dependent] -= 1
                if incoming[dependent] == 0:
                    ready.append(dependent)
        if len(ordered) != len(self._nodes):
            cyclic = ", ".join(node_id for node_id, count in incoming.items() if count > 0)
            raise WorkflowGraphError(f"Workflow graph contains a cycle: {cyclic}.")
        return tuple(ordered)

    def execution_waves(self, node_ids: Iterable[str] | None = None) -> tuple[tuple[WorkflowNode, ...], ...]:
        """Group nodes into waves whose members can run concurrently.

        Wave 0 holds nodes with no unfinished dependency inside the selection;
        wave *n* holds nodes whose dependencies all live in earlier waves. Nodes
        inside one wave are independent, so an executor may launch them at the
        same time without violating the dependency contract. Dependencies that
        are not part of the selection are treated as already satisfied, which is
        what an incremental re-run needs.
        """

        selected = {node.id for node in self._nodes} if node_ids is None else set(node_ids)
        unknown = selected - set(self._by_id)
        if unknown:
            raise WorkflowGraphError(f"Unknown workflow node(s): {', '.join(sorted(unknown))}.")
        remaining = {node_id: {dependency for dependency in self._by_id[node_id].depends_on if dependency in selected} for node_id in selected}
        waves: list[tuple[WorkflowNode, ...]] = []
        order = {node.id: index for index, node in enumerate(self.topological_order())}
        while remaining:
            ready = sorted((node_id for node_id, pending in remaining.items() if not pending), key=lambda node_id: order[node_id])
            if not ready:
                cyclic = ", ".join(sorted(remaining))
                raise WorkflowGraphError(f"Workflow graph contains a cycle: {cyclic}.")
            waves.append(tuple(self._by_id[node_id] for node_id in ready))
            for node_id in ready:
                del remaining[node_id]
            for pending in remaining.values():
                pending.difference_update(ready)
        return tuple(waves)

    def dependents_of(self, node_ids: Iterable[str]) -> set[str]:
        selected = set(node_ids)
        dependents: dict[str, list[str]] = defaultdict(list)
        for node in self._nodes:
            for dependency in node.depends_on:
                dependents[dependency].append(node.id)
        queue = deque(selected)
        while queue:
            node_id = queue.popleft()
            for dependent in dependents[node_id]:
                if dependent not in selected:
                    selected.add(dependent)
                    queue.append(dependent)
        return selected

    def affected_by_parameter(self, path: str) -> tuple[WorkflowNode, ...]:
        """Return nodes invalidated by a parameter path plus their dependents."""

        group = path.split(".", 1)[0]
        stage = {
            "geometry": Stage.CAD,
            "cad": Stage.CAD,
            "mesh": Stage.MESH,
            "solve": Stage.SOLVE,
            "solver": Stage.SOLVE,
            "physics": Stage.SOLVE,
            "post": Stage.POST,
            "postprocess": Stage.POST,
        }.get(group, Stage.CAD)
        directly_affected = {
            node.id
            for node in self._nodes
            if node.stage == stage or path in node.watches or group in node.watches
        }
        if not directly_affected:
            directly_affected = {node.id for node in self._nodes if node.stage == Stage.CAD}
        affected = self.dependents_of(directly_affected)
        return tuple(node for node in self.topological_order() if node.id in affected)
