"""Tests for the plan loader and the CLI sweep flow.

These cover turning the optional ``[study]`` / ``[[metrics]]`` / ``[scheduler]``
sections of a project document into concrete overrides, metric specs, and a
worker count, and running an end-to-end sweep through the CLI against a tiny
echo "solver" so no real CAE software is needed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from cfdlab.orchestrator.cli import main
from cfdlab.orchestrator.plan import (
    PlanError,
    build_metrics,
    build_overrides,
    scheduler_workers,
)
from cfdlab.orchestrator.serialize import dumps


# --------------------------------------------------------------------------- #
# plan.build_overrides
# --------------------------------------------------------------------------- #
def test_build_overrides_full_factorial() -> None:
    document = {
        "study": {
            "design": "full_factorial",
            "factor": [
                {"path": "solve.mach", "values": [0.2, 0.5]},
                {"path": "geometry.aoa", "values": [0, 5]},
            ],
        }
    }
    overrides = build_overrides(document)
    assert len(overrides) == 4
    assert {"solve.mach": 0.2, "geometry.aoa": 0} in overrides


def test_build_overrides_one_at_a_time_uses_first_value_as_baseline() -> None:
    document = {
        "study": {
            "design": "one_at_a_time",
            "factor": [
                {"path": "solve.mach", "values": [0.3, 0.6]},
                {"path": "geometry.aoa", "values": [0, 5]},
            ],
        }
    }
    overrides = build_overrides(document)
    assert overrides[0] == {"solve.mach": 0.3, "geometry.aoa": 0}
    assert len(overrides) == 3


def test_build_overrides_latin_hypercube_is_seeded() -> None:
    document = {
        "study": {
            "design": "latin_hypercube",
            "samples": 8,
            "seed": 3,
            "factor": [{"path": "solve.mach", "low": 0.0, "high": 1.0}],
        }
    }
    first = build_overrides(document)
    assert len(first) == 8
    assert build_overrides(document) == first


def test_build_overrides_random_needs_samples() -> None:
    document = {
        "study": {
            "design": "random",
            "factor": [{"path": "solve.mach", "low": 0.0, "high": 1.0}],
        }
    }
    with pytest.raises(PlanError):
        build_overrides(document)


def test_build_overrides_without_study_raises() -> None:
    with pytest.raises(PlanError):
        build_overrides({})


def test_build_overrides_without_factor_raises() -> None:
    with pytest.raises(PlanError):
        build_overrides({"study": {"design": "full_factorial", "factor": []}})


def test_build_overrides_unknown_design_raises() -> None:
    document = {"study": {"design": "nope", "factor": [{"path": "x", "values": [1]}]}}
    with pytest.raises(PlanError):
        build_overrides(document)


# --------------------------------------------------------------------------- #
# plan.build_metrics / scheduler_workers
# --------------------------------------------------------------------------- #
def test_build_metrics_reads_array_of_tables() -> None:
    document = {"metrics": [{"name": "CL", "pattern": r"CL\s+([-0-9.]+)", "occurrence": "last"}]}
    specs = build_metrics(document)
    assert specs[0].name == "CL"


def test_build_metrics_absent_returns_empty() -> None:
    assert build_metrics({}) == []


def test_scheduler_workers_default_and_override() -> None:
    assert scheduler_workers({}) == 4
    assert scheduler_workers({"scheduler": {"workers": 2}}) == 2


def test_scheduler_workers_rejects_non_positive() -> None:
    with pytest.raises(PlanError):
        scheduler_workers({"scheduler": {"workers": 0}})


# --------------------------------------------------------------------------- #
# CLI --sweep end to end (echo "solver")
# --------------------------------------------------------------------------- #
def _write_project(tmp_path: Path) -> Path:
    # The "solver" echoes a line the metric can match: "CL <mach>".
    # Written as raw TOML because the project file uses arrays of tables
    # ([[study.factor]], [[metrics]]) that the minimal dumps() does not emit.
    python = json.dumps(sys.executable)
    toml = f"""
[parameters.solve]
mach = 0.0

[backends.solver]
command = [{python}, "-c", "import sys;print('CL', sys.argv[1])", "{{solve.mach}}"]

[workflow]
solve = "solver"

[study]
design = "full_factorial"

[[study.factor]]
path = "solve.mach"
values = [0.2, 0.5, 0.8]

[[metrics]]
name = "CL"
pattern = "CL\\\\s+([-0-9.]+)"

[scheduler]
workers = 2
"""
    path = tmp_path / "project.toml"
    path.write_text(toml, encoding="utf-8")
    return path


def test_cli_sweep_writes_csv_with_metric_per_case(tmp_path: Path) -> None:
    project = _write_project(tmp_path)
    output = tmp_path / "out.csv"
    code = main([str(project), "--sweep", str(output)])
    assert code == 0
    text = output.read_text(encoding="utf-8")
    lines = text.strip().splitlines()
    assert lines[0].split(",") == ["case", "succeeded", "solve.mach", "CL"]
    # Three cases, each echoing its own mach as CL.
    assert len(lines) == 4
    assert any(row.endswith("0.2") for row in lines[1:])
    assert any(row.endswith("0.8") for row in lines[1:])


def test_cli_sweep_reports_error_without_study(tmp_path: Path) -> None:
    document = {
        "parameters": {"solve": {"mach": 0.0}},
        "backends": {"solver": {"command": [sys.executable, "-c", "print(1)"]}},
        "workflow": {"solve": "solver"},
    }
    project = tmp_path / "project.toml"
    project.write_text(dumps(document), encoding="utf-8")
    assert main([str(project), "--sweep", str(tmp_path / "out.csv")]) == 1
