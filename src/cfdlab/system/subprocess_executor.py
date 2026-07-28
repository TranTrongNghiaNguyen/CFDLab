# src/cfdlab/system/subprocess_executor.py

"""Operating-system subprocess executor."""

from __future__ import annotations

import subprocess

from collections.abc import Mapping
from collections.abc import Sequence
from datetime import UTC
from datetime import datetime
from pathlib import Path

from .process import ProcessResult


class SubprocessExecutor:
    """
    Execute external operating-system processes.

    This class never raises because a process exits with a
    non-zero exit code. The caller decides whether the result
    represents success or failure.
    """

    def execute(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        timeout: float | None = None,
    ) -> ProcessResult:

        started = datetime.now(UTC)

        completed = subprocess.run(
            list(command),
            cwd=cwd,
            env=dict(env) if env is not None else None,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )

        finished = datetime.now(UTC)

        return ProcessResult(
            command=tuple(command),
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            duration=finished - started,
        )