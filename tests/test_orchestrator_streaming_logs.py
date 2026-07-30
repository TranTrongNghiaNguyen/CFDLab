from __future__ import annotations

import time
from pathlib import Path

from cfdlab.orchestrator.backend import CommandBackend
from cfdlab.orchestrator.config import load_project_config
from cfdlab.orchestrator.engine import Stage
from cfdlab.orchestrator.watch import ProjectWatcher


def _project(tmp_path: Path, body: str) -> ProjectWatcher:
    project = tmp_path / "project.toml"
    project.write_text(body, encoding="utf-8")
    return ProjectWatcher(load_project_config(project))


def test_output_appears_in_the_log_while_the_program_is_still_running(tmp_path: Path) -> None:
    """The point of streaming: readable progress before the program exits.

    The stand-in solver prints a line, then sleeps. If output were buffered until
    exit, the log would still be empty while the process is alive.
    """

    backend = CommandBackend(
        "solver",
        ("sh", "-c", "echo 'iteration 1'; sleep 2; echo 'iteration 2'"),
        cwd=tmp_path,
    )
    log = tmp_path / "solve.out.log"

    import threading

    result: list = []
    worker = threading.Thread(target=lambda: result.append(backend.execute({}, stdout_path=log)))
    worker.start()
    try:
        deadline = time.monotonic() + 1.5
        seen = ""
        while time.monotonic() < deadline and "iteration 1" not in seen:
            if log.exists():
                seen = log.read_text(encoding="utf-8")
            time.sleep(0.05)
        assert "iteration 1" in seen
        assert "iteration 2" not in seen
    finally:
        worker.join(timeout=15)

    assert "iteration 2" in result[0].stdout


def test_a_run_writes_one_log_pair_per_stage(tmp_path: Path) -> None:
    watcher = _project(
        tmp_path,
        """
[parameters.mesh]
size = 0.1

[backends.mesher]
command = ["sh", "-c", "echo meshing"]

[backends.solver]
command = ["sh", "-c", "echo solving 1>&2"]

[workflow]
mesh = "mesher"
solve = "solver"
""",
    )

    watcher.engine.run()

    assert (tmp_path / "logs" / "mesh.out.log").read_text(encoding="utf-8").strip() == "meshing"
    assert (tmp_path / "logs" / "solve.err.log").read_text(encoding="utf-8").strip() == "solving"


def test_log_paths_live_under_the_project_root(tmp_path: Path) -> None:
    watcher = _project(
        tmp_path,
        """
[backends.solver]
command = ["echo", "solve"]

[workflow]
solve = "solver"
""",
    )

    out_path, err_path = watcher.engine.log_paths("solve")

    assert out_path == tmp_path / "logs" / "solve.out.log"
    assert err_path == tmp_path / "logs" / "solve.err.log"


def test_a_timeout_is_recorded_in_the_log_the_user_is_tailing(tmp_path: Path) -> None:
    backend = CommandBackend("solver", ("sleep", "30"), cwd=tmp_path, timeout=0.3)
    err_log = tmp_path / "solve.err.log"

    result = backend.execute({}, stderr_path=err_log)

    assert result.timed_out
    assert result.returncode == 124
    assert "Timed out" in err_log.read_text(encoding="utf-8")


def test_the_streamed_log_is_still_returned_on_the_result(tmp_path: Path) -> None:
    """Callers that scrape stdout for metrics must keep working unchanged."""

    backend = CommandBackend("post", ("sh", "-c", "echo 'CL: 0.42'"), cwd=tmp_path)

    result = backend.execute({}, stdout_path=tmp_path / "post.out.log")

    assert "CL: 0.42" in result.stdout
    assert result.stdout_path == tmp_path / "post.out.log"


def test_each_sweep_case_keeps_its_own_logs(tmp_path: Path) -> None:
    """A shared log file would make a parallel batch impossible to debug."""

    from cfdlab.orchestrator.cli import _sweep

    watcher = _project(
        tmp_path,
        """
[parameters.solve]
aoa = 0.0

[backends.solver]
command = ["sh", "-c", 'echo "running aoa {solve.aoa}"']

[workflow]
solve = "solver"

[study]
design = "full_factorial"

[[study.factor]]
path = "solve.aoa"
values = [1.0, 2.0]
""",
    )

    _sweep(watcher, tmp_path / "out.csv")

    logs = sorted(tmp_path.glob("runs/*/case_*/logs/solve.out.log"))
    assert len(logs) == 2
    assert {path.read_text(encoding="utf-8").strip() for path in logs} == {"running aoa 1.0", "running aoa 2.0"}


def test_stage_logs_are_replaced_not_appended_on_a_rerun(tmp_path: Path) -> None:
    """A stale log from the previous run would be read as this run's output."""

    watcher = _project(
        tmp_path,
        """
[parameters.solve]
aoa = 1.0

[backends.solver]
command = ["sh", "-c", 'echo "aoa {solve.aoa}"']

[workflow]
solve = "solver"
""",
    )

    watcher.engine.run()
    watcher.engine.update_parameter("solve.aoa", 2.0)
    watcher.engine.run([Stage.SOLVE])

    text = (tmp_path / "logs" / "solve.out.log").read_text(encoding="utf-8")
    assert text.strip() == "aoa 2.0"
