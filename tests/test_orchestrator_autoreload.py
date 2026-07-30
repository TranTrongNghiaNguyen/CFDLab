"""Behaviour tests for background hot reload.

Saving the project file must re-run the affected stages while the user keeps
typing, without restarting the orchestrator process.
"""

from __future__ import annotations

import time
from pathlib import Path

from cfdlab.orchestrator import AutoReloader, ProjectWatcher, load_project_config

_PROJECT = """
[parameters.mesh]
size = 0.01

[workflow]
mesh = "mesher"

[backends.mesher]
command = ["sh", "-c", "printf '{mesh.size}' > mesh.out"]
"""


def _watcher(tmp_path: Path) -> ProjectWatcher:
    path = tmp_path / "project.toml"
    path.write_text(_PROJECT, encoding="utf-8")
    return ProjectWatcher(load_project_config(path))


def _wait_for(predicate, timeout: float = 5.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.05)
    return False


def test_autoreload_runs_affected_stage_after_a_saved_edit(tmp_path: Path) -> None:
    watcher = _watcher(tmp_path)
    watcher.engine.run_dirty()
    reloader = AutoReloader(watcher, interval=0.05)
    reloader.start()
    try:
        # Simulate the user editing and saving the file in an editor.
        time.sleep(0.05)
        watcher.path.write_text(_PROJECT.replace("0.01", "0.004"), encoding="utf-8")
        assert _wait_for(lambda: (tmp_path / "mesh.out").read_text() == "0.004")
    finally:
        reloader.stop()

    reports, errors = reloader.drain()
    assert errors == []
    assert reports, "a saved edit should produce at least one run report"


def test_autoreload_stays_alive_after_a_broken_edit(tmp_path: Path) -> None:
    watcher = _watcher(tmp_path)
    reloader = AutoReloader(watcher, interval=0.05)
    reloader.start()
    collected: list[str] = []
    try:
        time.sleep(0.05)
        watcher.path.write_text("this is not = valid [toml", encoding="utf-8")

        def reported_error() -> bool:
            collected.extend(reloader.drain()[1])
            return bool(collected)

        assert _wait_for(reported_error)
        # A bad edit must be reported, not crash the watcher thread.
        assert reloader.running
    finally:
        reloader.stop()


def test_mark_saved_suppresses_a_reload_of_our_own_write(tmp_path: Path) -> None:
    watcher = _watcher(tmp_path)
    watcher.path.write_text(_PROJECT.replace("0.01", "0.02"), encoding="utf-8")
    watcher.mark_saved()

    assert watcher.poll_once() is None


def test_stop_is_idempotent(tmp_path: Path) -> None:
    reloader = AutoReloader(_watcher(tmp_path), interval=0.05)
    reloader.start()
    reloader.stop()
    reloader.stop()

    assert not reloader.running
