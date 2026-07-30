"""Dependency-aware execution engine for external CAE backends."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from .backend import BackendResult, CommandBackend



class Stage(str, Enum):
    CAD = "cad"
    MESH = "mesh"
    SOLVE = "solve"
    POST = "post"


_DEPENDENTS = {
    Stage.CAD: (Stage.CAD, Stage.MESH, Stage.SOLVE, Stage.POST),
    Stage.MESH: (Stage.MESH, Stage.SOLVE, Stage.POST),
    Stage.SOLVE: (Stage.SOLVE, Stage.POST),
    Stage.POST: (Stage.POST,),
}


@dataclass(frozen=True, slots=True)
class RunReport:
    results: dict[Stage | str, BackendResult]
    skipped: tuple[str, ...] = ()

    @property
    def succeeded(self) -> bool:
        return all(result.succeeded for result in self.results.values())

    @property
    def failed_nodes(self) -> tuple[str, ...]:
        return tuple(str(key.value if isinstance(key, Stage) else key) for key, result in self.results.items() if not result.succeeded)


class OrchestrationEngine:
    """Maintains a live project and re-runs only invalidated workflow stages."""

    def __init__(
        self,
        parameters: Mapping[str, Any],
        backends: Mapping[str, CommandBackend],
        stages: Mapping[Stage, str],
        graph: Any | None = None,
        project_root: str | Path | None = None,
    ) -> None:
        self.parameters = dict(parameters)
        self.backends = dict(backends)
        self.stages = dict(stages)
        self.graph = graph
        self.project_root = Path(project_root).resolve() if project_root is not None else Path.cwd().resolve()
        from .artifacts import ArtifactTracker
        from .state import StateStore

        self.artifacts = ArtifactTracker(self.project_root)
        self.state = StateStore(self.project_root / ".cfdlab" / "orchestrator-state.json", self.artifacts)

        self._dirty: set[Stage] = set(self.stages)
        self._dirty_nodes: set[str] = {node.id for node in self.graph.nodes} if self.graph is not None else set()

    def log_paths(self, label: str) -> tuple[Path, Path]:
        """Where a stage or node writes its live stdout and stderr.

        A mesher or solver can run for a long time with no visible progress. Its
        output goes to a file under ``logs/`` as it is produced, so the run can be
        followed with ``tail -f`` instead of waiting for the program to exit.
        """

        directory = self.project_root / "logs"
        return directory / f"{label}.out.log", directory / f"{label}.err.log"


    @property
    def dirty(self) -> set[Stage]:
        return set(self._dirty)

    @property
    def dirty_nodes(self) -> set[str]:
        return set(self._dirty_nodes)

    def update_parameter(self, path: str, value: Any) -> set[Stage]:
        if not path:
            raise ValueError("Parameter path cannot be empty.")
        parts = path.split(".")
        target = self.parameters
        for part in parts[:-1]:
            next_value = target.get(part)
            if next_value is None:
                next_value = {}
                target[part] = next_value
            if not isinstance(next_value, dict):
                raise ValueError(f"'{part}' is a value, not a parameter group.")
            target = next_value
        if target.get(parts[-1]) == value:
            return set()
        target[parts[-1]] = value
        if self.graph is not None:
            affected = {node.id for node in self.graph.affected_by_parameter(path)}
            self._dirty_nodes.update(affected)
            self.state.invalidate(affected)
            return {self.graph.node(node_id).stage for node_id in affected}
        return self.invalidate(_stage_for_parameter(parts[0]))

    def invalidate(self, stage: Stage) -> set[Stage]:
        invalidated = {candidate for candidate in _DEPENDENTS[stage] if candidate in self.stages}
        self._dirty.update(invalidated)
        if self.graph is not None:
            affected = {node.id for node in self.graph.nodes if node.stage in invalidated}
            affected = self.graph.dependents_of(affected)
            self._dirty_nodes.update(affected)
            self.state.invalidate(affected)
        return invalidated

    def replace_project(self, parameters: Mapping[str, Any], backends: Mapping[str, CommandBackend], stages: Mapping[Stage, str], graph: Any | None = None) -> None:
        self.parameters = dict(parameters)
        self.backends = dict(backends)
        self.stages = dict(stages)
        self.graph = graph
        self._dirty.update(self.stages)
        self._dirty_nodes.update({node.id for node in self.graph.nodes} if self.graph is not None else set())

    def run_dirty(self, workers: int = 1) -> RunReport:
        if self.graph is not None:
            return self.run_graph(self._dirty_nodes, workers=workers)
        return self.run(self._dirty)

    def stale_nodes(self) -> tuple[str, ...]:
        """Nodes whose recorded work no longer matches the project, in graph order.

        A node is stale when it has no successful record, or when its signature
        or its output files no longer match the record. This is the question a
        resume has to answer, and it is answered from the state file alone, so it
        works in a brand-new process after a crash or a Ctrl+C.
        """

        if self.graph is None:
            return ()
        stale: list[str] = []
        for node in self.graph.topological_order():
            backend = self.backends.get(node.backend)
            if backend is None:
                stale.append(node.id)
                continue
            signature = self.state.compute_signature(node, backend, self.parameters, self.project_root)
            if not self.state.is_current(node, signature, self.project_root):
                stale.append(node.id)
        return tuple(stale)

    def resume(self, workers: int = 1) -> RunReport:
        """Continue an interrupted run instead of starting it over.

        A fresh session marks every node dirty, which would re-run a mesh that
        already finished before the crash. Resume replaces that assumption with
        the recorded evidence: only nodes that are stale, plus everything
        downstream of them, are run. Losing a twelve-hour solve to a lost
        eight-hour mesh is the failure this prevents.
        """

        if self.graph is None:
            return self.run(self._dirty, workers=workers)
        stale = set(self.stale_nodes())
        self._dirty_nodes = set(self.graph.dependents_of(stale)) if stale else set()
        return self.run_graph(self._dirty_nodes, workers=workers)


    def run_iteration(self, node_ids: Iterable[str], workers: int = 1) -> RunReport:
        """Run these nodes unconditionally, as one pass of an iterative loop.

        Skipping unchanged work is right for a normal re-run and wrong inside a
        coupling loop: pass two of an FSI exchange has the same parameters as
        pass one, so signature matching would skip it and the loop would spin
        without ever advancing the solution. The recorded signatures for these
        nodes are therefore dropped before the pass, which also keeps the state
        file honest about the fact that they ran again.
        """

        if self.graph is None:
            raise ValueError("Iterative loops need a [[nodes]] graph.")
        ids = {node.id for node in self.graph.nodes} if node_ids is None else set(node_ids)
        unknown = ids - {node.id for node in self.graph.nodes}
        if unknown:
            raise ValueError(f"Unknown loop node(s): {', '.join(sorted(unknown))}.")
        self._dirty_nodes.update(ids)
        self.state.invalidate(ids)
        return self.run_graph(ids, workers=workers)

    def run(self, requested: Iterable[Stage] | None = None, workers: int = 1) -> RunReport:
        if self.graph is not None:
            requested_stages = set(self.stages) if requested is None else set(requested)
            requested_nodes = {node.id for node in self.graph.nodes if node.stage in requested_stages}
            return self.run_graph(self.graph.dependents_of(requested_nodes), workers=workers)
        requested_stages = set(self.stages) if requested is None else set(requested)
        results: dict[Stage | str, BackendResult] = {}
        for stage in Stage:
            if stage not in requested_stages or stage not in self.stages:
                continue
            out_path, err_path = self.log_paths(stage.value)
            result = self.backends[self.stages[stage]].execute(self.parameters, stdout_path=out_path, stderr_path=err_path)
            results[stage] = result

            self._dirty.discard(stage)
            if not result.succeeded:
                break
        return RunReport(results)

    def _execute_node(self, node: Any) -> tuple[BackendResult | None, str]:
        """Run one node unless its recorded signature is still current.

        Returns the backend result (None when the node was skipped) together with
        the signature so the caller can persist state after the wave completes.
        """

        backend = self.backends[node.backend]
        signature = self.state.compute_signature(node, backend, self.parameters, self.project_root)
        if node.id not in self._dirty_nodes and self.state.is_current(node, signature, self.project_root):
            return None, signature
        self.artifacts.validate_inputs(node)
        out_path, err_path = self.log_paths(node.id)
        return backend.execute(self.parameters, stdout_path=out_path, stderr_path=err_path), signature


    def _record(self, node: Any, result: BackendResult, signature: str) -> None:
        """Persist the outcome, refusing to call a node successful on a broken contract.

        A program can exit 0 and still not write its promised artifact (wrong
        path, silent license failure, empty export). Treating that as success
        would poison every downstream node, so the artifact check runs first and
        a violation is recorded as a failure.
        """

        from .artifacts import ArtifactError

        if result.succeeded:
            try:
                self.artifacts.validate_outputs(node)
            except ArtifactError:

                self.state.mark_failed(node, signature, result, self.project_root)
                raise
            self.state.mark_succeeded(node, signature, result, self.project_root)
            self._dirty_nodes.discard(node.id)
            self._dirty.discard(node.stage)
        else:
            self.state.mark_failed(node, signature, result, self.project_root)


    def run_graph(self, requested: Iterable[str] | None = None, workers: int = 1) -> RunReport:
        if self.graph is None:
            return self.run()
        if workers > 1:
            return self.run_graph_parallel(requested, workers)
        requested_nodes = {node.id for node in self.graph.nodes} if requested is None else set(requested)
        results: dict[Stage | str, BackendResult] = {}
        skipped: list[str] = []
        for node in self.graph.topological_order():
            if node.id not in requested_nodes:
                continue
            result, signature = self._execute_node(node)
            if result is None:
                skipped.append(node.id)
                continue
            results[node.id] = result
            self._record(node, result, signature)
            if not result.succeeded:
                break
        self.state.save()
        return RunReport(results, tuple(skipped))

    def run_graph_parallel(self, requested: Iterable[str] | None = None, workers: int = 4) -> RunReport:
        """Run the selected nodes wave by wave, concurrently inside each wave.

        Independent branches (for example two mesh variants feeding two solves)
        overlap their external programs, while the dependency contract is still
        honoured because a wave only starts once every earlier wave finished. A
        failure stops the run after the current wave so no node consumes an
        artifact that was never produced.
        """

        if self.graph is None:
            return self.run()
        if workers < 1:
            raise ValueError("workers must be at least 1.")
        requested_nodes = {node.id for node in self.graph.nodes} if requested is None else set(requested)
        results: dict[Stage | str, BackendResult] = {}
        skipped: list[str] = []
        for wave in self.graph.execution_waves(requested_nodes):
            if len(wave) == 1:
                outcomes = [(wave[0], *self._execute_node(wave[0]))]
            else:
                with ThreadPoolExecutor(max_workers=min(workers, len(wave))) as pool:
                    futures = [(node, pool.submit(self._execute_node, node)) for node in wave]
                    outcomes = [(node, *future.result()) for node, future in futures]
            for node, result, signature in outcomes:
                if result is None:
                    skipped.append(node.id)
                    continue
                results[node.id] = result
                self._record(node, result, signature)
            if any(result is not None and not result.succeeded for _, result, _ in outcomes):
                break
        self.state.save()
        return RunReport(results, tuple(skipped))


def _stage_for_parameter(group: str) -> Stage:
    return {
        "geometry": Stage.CAD,
        "cad": Stage.CAD,
        "mesh": Stage.MESH,
        "solve": Stage.SOLVE,
        "solver": Stage.SOLVE,
        "physics": Stage.SOLVE,
        "post": Stage.POST,
        "postprocess": Stage.POST,
    }.get(group, Stage.CAD)
