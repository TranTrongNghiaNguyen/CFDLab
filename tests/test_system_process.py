# tests/test_system_process.py

from datetime import timedelta

from cfdlab.system.process import ProcessResult


def test_process_result_succeeded_when_returncode_zero() -> None:
    result = ProcessResult(
        command=("python",),
        returncode=0,
        stdout="",
        stderr="",
        duration=timedelta(seconds=1),
    )

    assert result.succeeded


def test_process_result_failed_when_returncode_non_zero() -> None:
    result = ProcessResult(
        command=("python",),
        returncode=1,
        stdout="",
        stderr="error",
        duration=timedelta(seconds=1),
    )

    assert not result.succeeded