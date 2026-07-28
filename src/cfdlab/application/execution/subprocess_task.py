# src/cfdlab/application/execution/subprocess_task.py

from __future__ import annotations

from collections.abc import Mapping
from collections.abc import Sequence
from pathlib import Path

from .task import ExecutionTask


class SubprocessTask(ExecutionTask):
    """
    Immutable description of an external process execution.
    """

    def __init__(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        timeout: float | None = None,
    ) -> None:
        self._command = tuple(command)
        self._cwd = cwd
        self._env = dict(env) if env is not None else None
        self._timeout = timeout

    @property
    def name(self) -> str:
        return self._command[0]

    @property
    def command(self) -> tuple[str, ...]:
        return self._command

    @property
    def cwd(self) -> Path | None:
        return self._cwd

    @property
    def env(self) -> Mapping[str, str] | None:
        return self._env

    @property
    def timeout(self) -> float | None:
        return self._timeout

    def validate(self) -> None:
        if not self._command:
            raise ValueError("Command must not be empty.")