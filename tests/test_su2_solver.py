# tests/test_su2_solver.py

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from unittest.mock import Mock

import pytest

from cfdlab.su2.solver import SU2Solver
from cfdlab.system.process import ProcessResult


def make_solver() -> SU2Solver:
    """Create an SU2Solver instance without locating a real executable."""

    solver = SU2Solver.__new__(SU2Solver)

    solver.executable = "SU2_CFD"
    solver.logger = Mock()
    solver._process = Mock()

    return solver


def make_result(
    *,
    returncode: int = 0,
    stdout: str = "",
    stderr: str = "",
    command: tuple[str, ...] = ("SU2_CFD",),
) -> ProcessResult:
    """Create a fake process result."""

    return ProcessResult(
        command=command,
        returncode=returncode,
        stdout=stdout,
        stderr=stderr,
        duration=timedelta(),
    )


def test_version_uses_subprocess_executor():

    solver = make_solver()

    solver._process.execute.return_value = make_result(
        stdout="SU2 v8.3.0\nUsage...",
        command=("SU2_CFD", "-h"),
    )

    version = solver.version()

    solver._process.execute.assert_called_once_with(
        [
            "SU2_CFD",
            "-h",
        ]
    )

    assert version == "SU2 v8.3.0"


def test_version_returns_unknown_when_process_fails():

    solver = make_solver()

    solver._process.execute.return_value = make_result(
        returncode=1,
        stderr="error",
        command=("SU2_CFD", "-h"),
    )

    assert solver.version() == "Unknown"


def test_version_returns_unknown_when_stdout_is_empty():

    solver = make_solver()

    solver._process.execute.return_value = make_result(
        stdout="",
        command=("SU2_CFD", "-h"),
    )

    assert solver.version() == "Unknown"


def test_run_uses_subprocess_executor(tmp_path):

    solver = make_solver()

    solver._process.execute.return_value = make_result()

    config = tmp_path / "case.cfg"
    config.write_text("")

    solver.run(config)

    solver._process.execute.assert_called_once_with(
        [
            "SU2_CFD",
            "case.cfg",
        ],
        cwd=Path(tmp_path),
    )


def test_run_raises_runtime_error(tmp_path):

    solver = make_solver()

    solver._process.execute.return_value = make_result(
        returncode=1,
        stderr="Fatal Error",
    )

    config = tmp_path / "case.cfg"
    config.write_text("")

    with pytest.raises(RuntimeError, match="Fatal Error"):
        solver.run(config)


def test_run_missing_config(tmp_path):

    solver = make_solver()

    with pytest.raises(FileNotFoundError):
        solver.run(tmp_path / "missing.cfg")