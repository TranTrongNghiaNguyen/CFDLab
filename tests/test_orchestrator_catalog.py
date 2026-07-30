"""Tests for built-in backend preset catalog."""

from __future__ import annotations

import builtins

import pytest

from cfdlab.orchestrator.catalog import get_preset, list_presets, render_preset_toml
from cfdlab.orchestrator.cli import repl
from cfdlab.orchestrator.config import load_project_config
from cfdlab.orchestrator.watch import ProjectWatcher
from cfdlab.orchestrator.serialize import dumps


def test_catalog_lists_common_cae_presets() -> None:
    names = {preset.name for preset in list_presets()}
    assert {"freecad-step", "gmsh-step-3d", "su2-serial", "openfoam-simplefoam", "paraview-pvpython"}.issubset(names)


def test_catalog_filters_by_stage() -> None:
    solve_presets = list_presets("solve")
    assert solve_presets
    assert all(preset.stage == "solve" for preset in solve_presets)


def test_get_preset_returns_command_template() -> None:
    preset = get_preset("gmsh-step-3d")
    assert preset.stage == "mesh"
    assert preset.command[:2] == ("gmsh", "{mesh.input}")
    assert preset.parameters["mesh"]["output"] == "mesh.su2"


def test_get_unknown_preset_raises() -> None:
    with pytest.raises(KeyError):
        get_preset("missing-tool")


def test_render_preset_toml_can_be_pasted_into_project() -> None:
    snippet = render_preset_toml("su2-mpi", backend_name="my_su2")
    assert "[workflow]" in snippet
    assert 'solve = "my_su2"' in snippet
    assert "[backends.my_su2]" in snippet
    assert '"mpirun"' in snippet
    assert '"{solve.ranks}"' in snippet


def _watcher(tmp_path):
    document = {
        "parameters": {"solve": {"config": "case.cfg", "ranks": 2}},
        "backends": {"solver": {"command": ["echo", "ok"]}},
        "workflow": {"solve": "solver"},
    }
    path = tmp_path / "project.toml"
    path.write_text(dumps(document), encoding="utf-8")
    return ProjectWatcher(load_project_config(path))


def test_repl_presets_command_lists_presets(tmp_path, monkeypatch, capsys) -> None:
    inputs = iter(["presets", "exit"])
    monkeypatch.setattr(builtins, "input", lambda _prompt: next(inputs))
    assert repl(_watcher(tmp_path)) == 0
    output = capsys.readouterr().out
    assert "gmsh-step-3d" in output
    assert "su2-serial" in output


def test_repl_preset_command_prints_toml_snippet(tmp_path, monkeypatch, capsys) -> None:
    inputs = iter(["preset su2-serial", "exit"])
    monkeypatch.setattr(builtins, "input", lambda _prompt: next(inputs))
    assert repl(_watcher(tmp_path)) == 0
    output = capsys.readouterr().out
    assert "[backends.su2_serial]" in output
    assert 'command = ["SU2_CFD", "{solve.config}"]' in output
