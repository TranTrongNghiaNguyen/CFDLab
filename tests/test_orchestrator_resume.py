"""Resuming an interrupted run instead of repeating finished work.

The failure these tests guard against is concrete: an eight-hour mesh finishes,
the solve dies overnight, and the next morning's session re-meshes from scratch
because a fresh process assumes nothing is done. Every backend here is a shell
utility that appends to a counter file, so a re-run is directly observable.
"""

from __future__ import annotations

from pathlib import Path

from cfdlab.orchestrator import (
    CommandBackend,
    OrchestrationEngine,
    Stage,
    WorkflowGraph,
    WorkflowNode,
)


def _counting_writer(name: str, target: str, root: Path) -> CommandBackend:
    """Write ``target`` and record one line in ``<name>.runs`` for each launch."""

    script = f"printf data > {target}; printf 'x\\n' >> {name}.runs"
    return CommandBackend(name, ("sh", "-c", script), cwd=root)


def _launches(root: Path, name: str) -> int:
    path = root / f"{name}.runs"
    return 0 if not path.exists() else len(path.read_text().splitlines())


def _graph() -> WorkflowGraph:
    return WorkflowGraph(
        [
            WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",)),
            WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", depends_on=("cad",), consumes=("model.step",), produces=("mesh.su2",)),
            WorkflowNode(id="solve", stage=Stage.SOLVE, backend="solve", depends_on=("mesh",), consumes=("mesh.su2",), produces=("flow.dat",)),
        ]
    )


def _engine(root: Path, solve: CommandBackend) -> OrchestrationEngine:
    """A fresh engine over the same project root, as a new process would build."""

    backends = {
        "cad": _counting_writer("cad", "model.step", root),
        "mesh": _counting_writer("mesh", "mesh.su2", root),
        "solve": solve,
    }
    stages = {Stage.CAD: "cad", Stage.MESH: "mesh", Stage.SOLVE: "solve"}
    return OrchestrationEngine({"geometry": {"chord": 1.0}}, backends, stages, graph=_graph(), project_root=root)


def _failing_solve(root: Path) -> CommandBackend:
    return CommandBackend("solve", ("sh", "-c", "printf 'x\\n' >> solve.runs; exit 1"), cwd=root)


def _working_solve(root: Path) -> CommandBackend:
    return _counting_writer("solve", "flow.dat", root)


def test_resume_keeps_finished_upstream_work(tmp_path: Path) -> None:
    first = _engine(tmp_path, _failing_solve(tmp_path))
    report = first.run_graph()

    assert not report.succeeded
    assert _launches(tmp_path, "cad") == 1
    assert _launches(tmp_path, "mesh") == 1

    # A new engine over the same root stands in for restarting the program.
    second = _engine(tmp_path, _working_solve(tmp_path))
    resumed = second.resume()

    assert resumed.succeeded
    assert "solve" in resumed.results
    assert _launches(tmp_path, "cad") == 1, "CAD was already recorded as done"
    assert _launches(tmp_path, "mesh") == 1, "the expensive mesh must not be repeated"
    assert (tmp_path / "flow.dat").exists()


def test_stale_nodes_names_only_the_unfinished_work(tmp_path: Path) -> None:
    _engine(tmp_path, _failing_solve(tmp_path)).run_graph()

    stale = _engine(tmp_path, _failing_solve(tmp_path)).stale_nodes()

    assert stale == ("solve",)


def test_resume_reports_nothing_to_do_when_everything_is_current(tmp_path: Path) -> None:
    _engine(tmp_path, _working_solve(tmp_path)).run_graph()

    second = _engine(tmp_path, _working_solve(tmp_path))

    assert second.stale_nodes() == ()
    assert second.resume().results == {}


def test_resume_reruns_a_node_whose_output_was_deleted(tmp_path: Path) -> None:
    """A hand-deleted mesh is stale even though its parameters never changed.

    The solve goes stale with it: the file it consumed is gone, so its recorded
    input digest no longer describes reality. Reporting both is what stops a
    resume from solving against a mesh that is not there.
    """

    _engine(tmp_path, _working_solve(tmp_path)).run_graph()
    (tmp_path / "mesh.su2").unlink()

    second = _engine(tmp_path, _working_solve(tmp_path))
    assert second.stale_nodes() == ("mesh", "solve")

    second.resume()

    assert _launches(tmp_path, "cad") == 1, "an intact CAD result stays untouched"
    assert _launches(tmp_path, "mesh") == 2
    assert _launches(tmp_path, "solve") == 2, "the solve depends on the remade mesh"


def test_resume_without_a_graph_falls_back_to_stage_order(tmp_path: Path) -> None:
    backends = {"cad": _counting_writer("cad", "model.step", tmp_path)}
    engine = OrchestrationEngine({}, backends, {Stage.CAD: "cad"}, project_root=tmp_path)

    report = engine.resume()

    assert report.succeeded
    assert _launches(tmp_path, "cad") == 1
