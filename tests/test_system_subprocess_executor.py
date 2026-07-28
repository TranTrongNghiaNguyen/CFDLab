# tests/test_system_subprocess_executor.py

import sys

from cfdlab.system.subprocess_executor import SubprocessExecutor


def test_execute_returns_successful_process_result() -> None:
    executor = SubprocessExecutor()

    result = executor.execute(
        [
            sys.executable,
            "-c",
            "print('hello')",
        ]
    )

    assert result.succeeded
    assert result.returncode == 0
    assert result.stdout.strip() == "hello"
    assert result.stderr == ""
    assert result.command == (
        sys.executable,
        "-c",
        "print('hello')",
    )


def test_execute_returns_failed_process_result() -> None:
    executor = SubprocessExecutor()

    result = executor.execute(
        [
            sys.executable,
            "-c",
            "import sys; sys.exit(5)",
        ]
    )

    assert not result.succeeded
    assert result.returncode == 5


def test_execute_captures_stderr() -> None:
    executor = SubprocessExecutor()

    result = executor.execute(
        [
            sys.executable,
            "-c",
            (
                "import sys;"
                "print('failure', file=sys.stderr);"
                "sys.exit(1)"
            ),
        ]
    )

    assert not result.succeeded
    assert result.stderr.strip() == "failure"