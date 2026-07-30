from __future__ import annotations

from pathlib import Path

from cfdlab.orchestrator.aero import AerodynamicSweep, polar_metrics
from cfdlab.orchestrator.capabilities import BackendProfile, ToolKind
from cfdlab.orchestrator.templates import InputDeck, render_text
from cfdlab.orchestrator.workspace import CaseWorkspace, RunContext


def test_case_workspace_creates_research_run_layout(tmp_path: Path) -> None:
    workspace = CaseWorkspace(tmp_path, run_id="polar", case_id="aoa_2")
    context = workspace.context({"geometry": {"aoa": 2.0}})

    assert context.case_root == tmp_path / "runs" / "polar" / "aoa_2"
    assert context.inputs_dir.is_dir()
    assert context.artifacts_dir.is_dir()
    assert context.logs_dir.is_dir()
    assert context.results_dir.is_dir()
    assert context.state_dir.is_dir()
    assert context.template_scope()["case"]["root"] == str(context.case_root)


def test_input_deck_renders_template_into_case_inputs(tmp_path: Path) -> None:
    template = tmp_path / "su2.cfg.in"
    template.write_text("AOA={geometry.aoa}\nMACH={solve.mach}\nMESH={artifacts.mesh}\n")
    context = CaseWorkspace(tmp_path, run_id="r", case_id="c").context(
        {"geometry": {"aoa": 3.0}, "solve": {"mach": 0.72}},
        artifacts={"mesh": "mesh.su2"},
    )

    output = InputDeck(template=template, output="case.cfg").render(context)

    assert output == context.inputs_dir / "case.cfg"
    assert output.read_text() == f"AOA=3.0\nMACH=0.72\nMESH={context.artifact_path('mesh.su2')}\n"


def test_render_text_supports_context_paths() -> None:
    context = RunContext.from_root(Path("/tmp/case"), {"resources": {"ranks": 8}})
    assert render_text("mpirun -np {resources.ranks} log={logs.solver}", context.template_scope()).endswith("log=/tmp/case/logs/solver")


def test_backend_profile_declares_commercial_and_open_source_capabilities() -> None:
    su2 = BackendProfile(name="su2", kind=ToolKind.SOLVER, executable="SU2_CFD", capabilities=("cfd", "mpi"), open_source=True)
    fluent = BackendProfile(name="fluent", kind=ToolKind.SOLVER, executable="fluent", capabilities=("cfd", "commercial", "mpi"), requires_license=True)

    assert su2.supports("mpi")
    assert fluent.requires_license
    assert not fluent.open_source


def test_aerodynamic_sweep_builds_polar_case_overrides() -> None:
    sweep = AerodynamicSweep(angles=(-2.0, 0.0, 2.0), mach=(0.3, 0.7), reynolds=(1_000_000.0,))

    cases = sweep.overrides()

    assert len(cases) == 6
    assert cases[0] == {"geometry.aoa": -2.0, "solve.mach": 0.3, "physics.reynolds": 1_000_000.0}


def test_polar_metrics_returns_standard_aerospace_extractors() -> None:
    text = "CL = 0.42\nCD = 0.031\nCM = -0.02\nResidual = 1e-6\n"
    metrics = {spec.name: spec.extract(text) for spec in polar_metrics()}
    assert metrics == {"CL": 0.42, "CD": 0.031, "CM": -0.02, "residual": 1e-06}
