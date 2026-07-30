from __future__ import annotations

import sys
from pathlib import Path

import pytest

from cfdlab.orchestrator.artifacts import ArtifactError, ArtifactTracker
from cfdlab.orchestrator.backend import CommandBackend
from cfdlab.orchestrator.config import ProjectConfigurationError, load_project_config
from cfdlab.orchestrator.engine import OrchestrationEngine, Stage
from cfdlab.orchestrator.graph import WorkflowGraph, WorkflowNode, WorkflowGraphError
from cfdlab.orchestrator.state import StateStore


def test_workflow_graph_orders_dependencies_and_finds_affected_nodes() -> None:
    graph = WorkflowGraph(
        [
            WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",)),
            WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", depends_on=("cad",), consumes=("model.step",), produces=("mesh.su2",)),
            WorkflowNode(id="solve", stage=Stage.SOLVE, backend="solve", depends_on=("mesh",), consumes=("mesh.su2",)),
        ]
    )

    assert [node.id for node in graph.topological_order()] == ["cad", "mesh", "solve"]
    assert {node.id for node in graph.affected_by_parameter("mesh.size")} == {"mesh", "solve"}


def test_workflow_graph_rejects_cycles() -> None:
    with pytest.raises(WorkflowGraphError):
        WorkflowGraph(
            [
                WorkflowNode(id="a", stage=Stage.CAD, backend="cad", depends_on=("b",)),
                WorkflowNode(id="b", stage=Stage.MESH, backend="mesh", depends_on=("a",)),
            ]
        ).topological_order()


def test_project_config_loads_graph_nodes_without_breaking_legacy_workflow(tmp_path: Path) -> None:
    project = tmp_path / "project.toml"
    project.write_text(
        """
[parameters.geometry]
length = 1.0

[backends.cad]
command = ["echo", "cad"]

[backends.mesh]
command = ["echo", "mesh"]

[[nodes]]
id = "cad"
stage = "cad"
backend = "cad"
produces = ["model.step"]

[[nodes]]
id = "mesh"
stage = "mesh"
backend = "mesh"
depends_on = ["cad"]
consumes = ["model.step"]
produces = ["mesh.su2"]
""".strip()
    )
    config = load_project_config(project)
    assert config.graph is not None
    assert [node.id for node in config.graph.topological_order()] == ["cad", "mesh"]
    assert config.stages[Stage.CAD] == "cad"
    assert config.stages[Stage.MESH] == "mesh"


def test_project_config_rejects_node_with_unknown_backend(tmp_path: Path) -> None:
    project = tmp_path / "project.toml"
    project.write_text(
        """
[backends.cad]
command = ["echo", "cad"]

[[nodes]]
id = "cad"
stage = "cad"
backend = "missing"
""".strip()
    )
    with pytest.raises(ProjectConfigurationError):
        load_project_config(project)


def test_artifact_tracker_checks_inputs_and_outputs(tmp_path: Path) -> None:
    node = WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", consumes=("model.step",), produces=("mesh.su2",))
    tracker = ArtifactTracker(tmp_path)
    with pytest.raises(ArtifactError):
        tracker.validate_inputs(node)
    (tmp_path / "model.step").write_text("cad")
    tracker.validate_inputs(node)
    with pytest.raises(ArtifactError):
        tracker.validate_outputs(node)
    (tmp_path / "mesh.su2").write_text("mesh")
    tracker.validate_outputs(node)


def test_state_store_skips_unchanged_graph_node(tmp_path: Path) -> None:
    state = StateStore(tmp_path / ".cfdlab" / "state.json")
    backend = CommandBackend("mesh", ("echo", "{mesh.size}"), cwd=tmp_path)
    node = WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", consumes=("model.step",), produces=("mesh.su2",))
    parameters = {"mesh": {"size": 0.01}}
    (tmp_path / "model.step").write_text("cad")
    (tmp_path / "mesh.su2").write_text("mesh")

    signature = state.compute_signature(node, backend, parameters, tmp_path)
    assert not state.is_current(node, signature)
    state.mark_succeeded(node, signature)
    state.save()

    reloaded = StateStore(tmp_path / ".cfdlab" / "state.json")
    assert reloaded.is_current(node, signature)


def test_engine_runs_graph_and_skips_cached_nodes(tmp_path: Path) -> None:
    script = "from pathlib import Path; Path(__import__('sys').argv[1]).write_text('ok')"
    backends = {
        "cad": CommandBackend("cad", (sys.executable, "-c", script, "model.step"), cwd=tmp_path),
        "mesh": CommandBackend("mesh", (sys.executable, "-c", script, "mesh.su2"), cwd=tmp_path),
    }
    graph = WorkflowGraph(
        [
            WorkflowNode(id="cad", stage=Stage.CAD, backend="cad", produces=("model.step",)),
            WorkflowNode(id="mesh", stage=Stage.MESH, backend="mesh", depends_on=("cad",), consumes=("model.step",), produces=("mesh.su2",)),
        ]
    )
    engine = OrchestrationEngine({}, backends, {Stage.CAD: "cad", Stage.MESH: "mesh"}, graph=graph, project_root=tmp_path)
    first = engine.run_dirty()
    assert first.succeeded
    assert list(first.results) == ["cad", "mesh"]
    second = engine.run_dirty()
    assert second.results == {}
