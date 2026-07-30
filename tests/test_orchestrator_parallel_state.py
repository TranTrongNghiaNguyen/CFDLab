"""Behaviour tests for parallel waves, artifact digests, retries, and provenance.

Every backend here is a plain shell utility, which matches how the orchestrator
is meant to work: it launches other people's programs and never computes
anything itself.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.orchestrator import (
    ArtifactError,
    ArtifactTracker,
    CommandBackend,
    OrchestrationEngine,
    Stage,
    StateStore,
    WorkflowGraph,
    WorkflowNode,
    dataflow_issues,
    load_project_config,
    producers,
)
from cfdlab.orchestrator.config import ProjectConfigurationError


def _writer(name: str, target: str, root: Path, text: str = "data") -> CommandBackend:
    """A backend that writes a file, standing in for a real CAE program."""

    return CommandBackend(name, ("sh", "-c", f"printf {text} > {target}"), cwd=root)


# ----------------------------------------------------------------- graph waves


def test_execution_waves_group_independent_nodes() -> None:
    graph = WorkflowGraph(
        [
            WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",)),
            WorkflowNode(id="mesh_a", stage=Stage.MESH, backend="mesh", depends_on=("cad",), consumes=("model.step",), produces=("a.su2",)),
            WorkflowNode(id="mesh_b", stage=Stage.MESH, backend="mesh", depends_on=("cad",), consumes=("model.step",), produces=("b.su2",)),
            WorkflowNode(id="post", stage=Stage.POST, backend="post", depends_on=("mesh_a", "mesh_b")),
        ]
    )

    waves = [tuple(node.id for node in wave) for wave in graph.execution_waves()]

    assert waves == [("cad",), ("mesh_a", "mesh_b"), ("post",)]


def test_execution_waves_treat_unselected_dependencies_as_done() -> None:
    graph = WorkflowGraph(
        [
            WorkflowNode(id="cad", stage=Stage.CAD, backend="cad"),
            WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", depends_on=("cad",)),
        ]
    )

    waves = [tuple(node.id for node in wave) for wave in graph.execution_waves({"mesh"})]

    assert waves == [("mesh",)]


# ------------------------------------------------------------------- artifacts


def test_digest_ignores_touch_but_follows_content(tmp_path: Path) -> None:
    tracker = ArtifactTracker(tmp_path)
    (tmp_path / "mesh.su2").write_text("nodes")
    first = tracker.digest("mesh.su2")

    (tmp_path / "mesh.su2").write_text("nodes")
    assert tracker.digest("mesh.su2") == first

    (tmp_path / "mesh.su2").write_text("more nodes")
    assert tracker.digest("mesh.su2") != first


def test_empty_output_is_rejected_as_silent_failure(tmp_path: Path) -> None:
    node = WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",))
    (tmp_path / "model.step").write_text("")
    tracker = ArtifactTracker(tmp_path)

    with pytest.raises(ArtifactError, match="empty artifact"):
        tracker.validate_outputs(node)


def test_duplicate_producer_is_rejected() -> None:
    nodes = [
        WorkflowNode(id="mesh_a", stage=Stage.MESH, backend="mesh", produces=("mesh.su2",)),
        WorkflowNode(id="mesh_b", stage=Stage.MESH, backend="mesh", produces=("mesh.su2",)),
    ]

    with pytest.raises(ArtifactError, match="produced by both"):
        producers(nodes)


def test_dataflow_issue_reports_missing_dependency() -> None:
    nodes = [
        WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",)),
        WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", consumes=("model.step",)),
    ]

    issues = dataflow_issues(nodes)

    assert len(issues) == 1
    assert "does not depend on it" in issues[0]


# ----------------------------------------------------------------------- state


def test_edited_output_forces_a_rerun(tmp_path: Path) -> None:
    node = WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", produces=("mesh.su2",))
    backend = CommandBackend("mesh", ("true",), cwd=tmp_path)
    state = StateStore(tmp_path / ".cfdlab" / "state.json")
    (tmp_path / "mesh.su2").write_text("mesh")

    signature = state.compute_signature(node, backend, {}, tmp_path)
    state.mark_succeeded(node, signature, root=tmp_path)
    assert state.is_current(node, signature, tmp_path)

    (tmp_path / "mesh.su2").write_text("hand edited")
    assert not state.is_current(node, signature, tmp_path)


def test_changed_input_content_changes_the_signature(tmp_path: Path) -> None:
    node = WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", consumes=("model.step",))
    backend = CommandBackend("mesh", ("true",), cwd=tmp_path)
    state = StateStore(tmp_path / ".cfdlab" / "state.json")
    (tmp_path / "model.step").write_text("v1")

    first = state.compute_signature(node, backend, {}, tmp_path)
    (tmp_path / "model.step").write_text("v2")

    assert state.compute_signature(node, backend, {}, tmp_path) != first


def test_provenance_records_command_and_outputs(tmp_path: Path) -> None:
    node = WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",))
    backend = _writer("cad", "model.step", tmp_path)
    engine = OrchestrationEngine({}, {"cad": backend}, {Stage.CAD: "cad"}, graph=WorkflowGraph([node]), project_root=tmp_path)

    assert engine.run_graph().succeeded

    record = engine.state.record("cad")
    assert record is not None and record.succeeded
    assert record.command[0] == "sh"
    assert record.outputs["model.step"]["digest"]


# ---------------------------------------------------------------------- engine


def test_parallel_run_executes_every_node_in_dependency_order(tmp_path: Path) -> None:
    graph = WorkflowGraph(
        [
            WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",)),
            WorkflowNode(id="mesh_a", stage=Stage.MESH, backend="mesh_a", depends_on=("cad",), consumes=("model.step",), produces=("a.su2",)),
            WorkflowNode(id="mesh_b", stage=Stage.MESH, backend="mesh_b", depends_on=("cad",), consumes=("model.step",), produces=("b.su2",)),
        ]
    )
    backends = {
        "cad": _writer("cad", "model.step", tmp_path),
        "mesh_a": _writer("mesh_a", "a.su2", tmp_path),
        "mesh_b": _writer("mesh_b", "b.su2", tmp_path),
    }
    engine = OrchestrationEngine({}, backends, {Stage.CAD: "cad", Stage.MESH: "mesh_a"}, graph=graph, project_root=tmp_path)

    report = engine.run_graph(workers=4)

    assert report.succeeded
    assert set(report.results) == {"cad", "mesh_a", "mesh_b"}
    assert (tmp_path / "a.su2").exists() and (tmp_path / "b.su2").exists()


def test_second_run_skips_unchanged_nodes(tmp_path: Path) -> None:
    node = WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",))
    engine = OrchestrationEngine({}, {"cad": _writer("cad", "model.step", tmp_path)}, {Stage.CAD: "cad"}, graph=WorkflowGraph([node]), project_root=tmp_path)
    assert engine.run_graph().succeeded

    second = engine.run_graph()

    assert second.results == {}
    assert second.skipped == ("cad",)


def test_missing_output_is_recorded_as_failure(tmp_path: Path) -> None:
    node = WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",))
    engine = OrchestrationEngine({}, {"cad": CommandBackend("cad", ("true",), cwd=tmp_path)}, {Stage.CAD: "cad"}, graph=WorkflowGraph([node]), project_root=tmp_path)

    with pytest.raises(ArtifactError, match="did not produce"):
        engine.run_graph()

    record = engine.state.record("cad")
    assert record is not None and not record.succeeded


def test_parameter_change_reruns_only_affected_nodes(tmp_path: Path) -> None:
    graph = WorkflowGraph(
        [
            WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",), watches=("geometry",)),
            WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", depends_on=("cad",), consumes=("model.step",), produces=("mesh.su2",), watches=("mesh",)),
        ]
    )
    backends = {"cad": _writer("cad", "model.step", tmp_path), "mesh": _writer("mesh", "mesh.su2", tmp_path)}
    parameters = {"geometry": {"length": 1.0}, "mesh": {"size": 0.1}}
    engine = OrchestrationEngine(parameters, backends, {Stage.CAD: "cad", Stage.MESH: "mesh"}, graph=graph, project_root=tmp_path)
    assert engine.run_graph().succeeded

    engine.update_parameter("mesh.size", 0.05)
    report = engine.run_dirty()

    # Only the dirty node is even considered, so cad is not re-run at all.
    assert set(report.results) == {"mesh"}
    assert engine.state.record("cad").succeeded


# ---------------------------------------------------------------- backend policy


def test_retry_relaunches_a_failing_command(tmp_path: Path) -> None:
    flag = tmp_path / "flag"
    script = f"if [ -f {flag} ]; then exit 0; fi; touch {flag}; exit 1"
    backend = CommandBackend("flaky", ("sh", "-c", script), cwd=tmp_path, retries=1)

    result = backend.execute({})

    assert result.succeeded
    assert result.attempts == 2


def test_timeout_stops_a_hanging_program(tmp_path: Path) -> None:
    backend = CommandBackend("hang", ("sleep", "5"), cwd=tmp_path, timeout=0.2)

    result = backend.execute({})

    assert result.timed_out
    assert not result.succeeded


# ----------------------------------------------------------------------- config


def test_config_reads_timeout_and_retries(tmp_path: Path) -> None:
    project = tmp_path / "project.toml"
    project.write_text(
        """
[backends.cad]
command = ["true"]
timeout = 30.0
retries = 2
retry_delay = 0.5

[[nodes]]
id = "cad"
stage = "cad"
backend = "cad"
""",
        encoding="utf-8",
    )

    config = load_project_config(project)

    assert config.backends["cad"].timeout == 30.0
    assert config.backends["cad"].retries == 2
    assert config.backends["cad"].retry_delay == 0.5


def test_config_rejects_undeclared_dataflow(tmp_path: Path) -> None:
    project = tmp_path / "project.toml"
    project.write_text(
        """
[backends.cad]
command = ["true"]

[backends.mesh]
command = ["true"]

[[nodes]]
id = "cad"
stage = "cad"
backend = "cad"
produces = ["model.step"]

[[nodes]]
id = "mesh"
stage = "mesh"
backend = "mesh"
consumes = ["model.step"]
""",
        encoding="utf-8",
    )

    with pytest.raises(ProjectConfigurationError, match="does not depend on it"):
        load_project_config(project)
