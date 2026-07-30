"""Iterative loops: two-way coupling and transient marching.

A dependency graph runs once, which cannot express an FSI exchange that must be
repeated until the interface stops moving. These tests drive the loop with shell
utilities that append to a counter file, so "did it really run again?" is
observable rather than assumed.

The division of labour under test: the external tool writes the residual, CFDLab
reads it and decides whether to iterate. Nothing here interpolates between
meshes, and nothing computes a residual.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.orchestrator import (
    CommandBackend,
    CouplingLoop,
    LoopCondition,
    LoopError,
    MetricSpec,
    OrchestrationEngine,
    PlanError,
    Stage,
    WorkflowGraph,
    WorkflowNode,
    build_loops,
    find_loop,
    run_loop,
)


def _residual_metric() -> MetricSpec:
    return MetricSpec(name="interface_residual", pattern=r"residual\s+([-0-9.eE+]+)")


# ------------------------------------------------------------------ loop policy


def test_loop_stops_as_soon_as_the_condition_holds() -> None:
    """The tool's residual falls below tolerance on pass three, so pass four never runs."""

    loop = CouplingLoop("fsi", ("fluid", "solid"), max_iterations=10, until=LoopCondition(_residual_metric(), below=1e-4))
    residuals = {1: 1e-2, 2: 1e-3, 3: 5e-5, 4: 1e-9}
    ran: list[int] = []

    report = run_loop(loop, lambda index: (ran.append(index) or True), lambda index: residuals[index])

    assert report.converged
    assert ran == [1, 2, 3]
    assert report.performed == 3
    assert "reached at iteration 3" in report.reason


def test_loop_reports_failure_to_converge_rather_than_looking_finished() -> None:
    """A diverging case must not return a result that reads as converged."""

    loop = CouplingLoop("fsi", ("fluid", "solid"), max_iterations=3, until=LoopCondition(_residual_metric(), below=1e-6))

    report = run_loop(loop, lambda index: True, lambda index: 0.5)

    assert not report.converged
    assert report.performed == 3
    assert "max_iterations=3" in report.reason


def test_loop_stops_when_an_iteration_fails() -> None:
    """Iterating on a failed solve wastes hours and produces nothing."""

    loop = CouplingLoop("fsi", ("fluid", "solid"), max_iterations=10, until=LoopCondition(_residual_metric(), below=1e-4))

    report = run_loop(loop, lambda index: index < 2, lambda index: 1.0)

    assert not report.converged
    assert report.performed == 2
    assert "iteration 2 failed" in report.reason


def test_loop_stops_when_the_residual_cannot_be_read() -> None:
    """A threshold that never sees a number would silently burn every iteration."""

    loop = CouplingLoop("fsi", ("fluid",), max_iterations=50, until=LoopCondition(_residual_metric(), below=1e-4))

    report = run_loop(loop, lambda index: True, lambda index: None)

    assert not report.converged
    assert report.performed == 1
    assert "cannot read 'interface_residual'" in report.reason


def test_marching_loop_runs_every_step_without_a_condition() -> None:
    """A transient run of N time steps is N passes, with no convergence test."""

    loop = CouplingLoop("transient", ("solve",), max_iterations=5)
    ran: list[int] = []

    report = run_loop(loop, lambda index: (ran.append(index) or True))

    assert loop.marches
    assert report.converged
    assert ran == [1, 2, 3, 4, 5]
    assert "completed 5 iteration(s)" in report.reason


def test_condition_supports_an_upper_target() -> None:
    loop = CouplingLoop("ramp", ("solve",), max_iterations=5, until=LoopCondition(MetricSpec(name="lift", pattern=r"lift\s+([0-9.]+)"), above=10.0))

    report = run_loop(loop, lambda index: True, lambda index: float(index * 4))

    assert report.converged
    assert report.performed == 3


# -------------------------------------------------------------- configuration


def test_condition_rejects_a_missing_threshold() -> None:
    with pytest.raises(LoopError, match="needs 'below' or 'above'"):
        LoopCondition(_residual_metric())


def test_condition_rejects_two_thresholds() -> None:
    with pytest.raises(LoopError, match="cannot set both"):
        LoopCondition(_residual_metric(), below=1.0, above=2.0)


def test_loop_rejects_an_empty_node_list() -> None:
    with pytest.raises(LoopError, match="at least one node"):
        CouplingLoop("fsi", (), max_iterations=5)


def test_loop_rejects_a_repeated_node() -> None:
    with pytest.raises(LoopError, match="more than once"):
        CouplingLoop("fsi", ("fluid", "fluid"), max_iterations=5)


def test_build_loops_reads_a_coupling_loop_from_toml() -> None:
    document = {
        "loops": [
            {
                "id": "fsi",
                "nodes": ["fluid", "transfer", "solid"],
                "max_iterations": 50,
                "counter": "solve.coupling_step",
                "until": {"name": "interface_residual", "source": "coupling/residual.csv", "column": "residual", "below": 1e-4},
            }
        ]
    }

    loops = build_loops(document)

    assert len(loops) == 1
    assert loops[0].nodes == ("fluid", "transfer", "solid")
    assert loops[0].counter == "solve.coupling_step"
    assert loops[0].until.below == pytest.approx(1e-4)
    assert loops[0].until.metric.source == "coupling/residual.csv"
    assert not loops[0].marches


def test_build_loops_reads_a_marching_loop_without_a_condition() -> None:
    loops = build_loops({"loops": [{"id": "transient", "nodes": ["solve"], "max_iterations": 1000, "counter": "solve.step"}]})

    assert loops[0].marches
    assert loops[0].max_iterations == 1000


def test_build_loops_is_absent_by_default() -> None:
    assert build_loops({}) == []


def test_build_loops_rejects_duplicate_ids() -> None:
    document = {"loops": [{"id": "fsi", "nodes": ["a"], "max_iterations": 2}, {"id": "fsi", "nodes": ["b"], "max_iterations": 2}]}

    with pytest.raises(PlanError, match="ids must be unique"):
        build_loops(document)


def test_build_loops_requires_max_iterations() -> None:
    with pytest.raises(PlanError, match="integer 'max_iterations'"):
        build_loops({"loops": [{"id": "fsi", "nodes": ["a"]}]})


def test_find_loop_names_the_available_loops() -> None:
    loops = build_loops({"loops": [{"id": "fsi", "nodes": ["a"], "max_iterations": 2}]})

    assert find_loop(loops, "fsi").id == "fsi"
    with pytest.raises(LoopError, match="Available: fsi"):
        find_loop(loops, "cht")


# --------------------------------------------------------- engine integration


def _counting_backend(name: str, target: str, root: Path) -> CommandBackend:
    script = f"printf data > {target}; printf 'x\\n' >> {name}.runs"
    return CommandBackend(name, ("sh", "-c", script), cwd=root)


def _launches(root: Path, name: str) -> int:
    path = root / f"{name}.runs"
    return 0 if not path.exists() else len(path.read_text().splitlines())


def test_run_iteration_relaunches_nodes_whose_parameters_did_not_change(tmp_path: Path) -> None:
    """The heart of a coupling loop: pass two must run even though nothing changed.

    Signature-based skipping is correct for a normal re-run and fatal here. If
    the second pass were skipped, the loop would spin without advancing the
    solution while reporting success.
    """

    graph = WorkflowGraph(
        [
            WorkflowNode(id="fluid", stage=Stage.SOLVE, backend="fluid", produces=("forces.dat",)),
            WorkflowNode(id="solid", stage=Stage.SOLVE, backend="solid", depends_on=("fluid",), consumes=("forces.dat",), produces=("displacement.dat",)),
        ]
    )
    backends = {"fluid": _counting_backend("fluid", "forces.dat", tmp_path), "solid": _counting_backend("solid", "displacement.dat", tmp_path)}
    engine = OrchestrationEngine({}, backends, {Stage.SOLVE: "fluid"}, graph=graph, project_root=tmp_path)

    for _ in range(3):
        report = engine.run_iteration(("fluid", "solid"))
        assert report.succeeded
        assert not report.skipped, "a loop pass must never be skipped as up to date"

    assert _launches(tmp_path, "fluid") == 3
    assert _launches(tmp_path, "solid") == 3


def test_run_iteration_rejects_an_unknown_node(tmp_path: Path) -> None:
    graph = WorkflowGraph([WorkflowNode(id="fluid", stage=Stage.SOLVE, backend="fluid")])
    engine = OrchestrationEngine({}, {"fluid": _counting_backend("fluid", "f.dat", tmp_path)}, {Stage.SOLVE: "fluid"}, graph=graph, project_root=tmp_path)

    with pytest.raises(ValueError, match="Unknown loop node"):
        engine.run_iteration(("fluid", "typo"))


def test_run_iteration_needs_a_graph(tmp_path: Path) -> None:
    engine = OrchestrationEngine({}, {"solve": _counting_backend("solve", "f.dat", tmp_path)}, {Stage.SOLVE: "solve"}, project_root=tmp_path)

    with pytest.raises(ValueError, match="need a \\[\\[nodes\\]\\] graph"):
        engine.run_iteration(("solve",))
