"""Backend adapters that convert engineering intent into process commands.

A backend is nothing more than an argument-vector template plus an optional
working directory and environment. CFDLab owns no engineering software; it only
launches the program named in the template. Any CAD, meshing, solving, or
post-processing tool can be plugged in by writing its command line and unplugged
by deleting it, with no change to CFDLab code.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from contextlib import ExitStack
from dataclasses import dataclass, field

import hashlib
import json
from pathlib import Path
from shutil import which
from string import Formatter
import subprocess
import os
from tempfile import TemporaryFile
import time

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .templates import InputDeck


class BackendConfigurationError(ValueError):
    """Raised when a backend cannot be rendered from project parameters."""


@dataclass(frozen=True, slots=True)
class BackendResult:
    command: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str
    duration_seconds: float | None = None
    stdout_path: Path | None = None
    stderr_path: Path | None = None
    timed_out: bool = False
    attempts: int = 1

    @property
    def succeeded(self) -> bool:
        return self.returncode == 0



def _lookup(parameters: Mapping[str, Any], path: str) -> Any:
    value: Any = parameters
    for part in path.split("."):
        if not isinstance(value, Mapping) or part not in value:
            raise BackendConfigurationError(f"No value supplied for '{{{path}}}'.")
        value = value[part]
    return value


def _render(template: str, parameters: Mapping[str, Any]) -> str:
    rendered: list[str] = []
    for literal, field_name, format_spec, conversion in Formatter().parse(template):
        rendered.append(literal)
        if field_name is None:
            continue
        if not field_name or any(token in field_name for token in "[]"):
            raise BackendConfigurationError("Only dotted parameter names are supported.")
        value = _lookup(parameters, field_name)
        if conversion == "r":
            value = repr(value)
        elif conversion == "s":
            value = str(value)
        elif conversion is not None:
            raise BackendConfigurationError(f"Unsupported conversion '!{conversion}'.")
        rendered.append(format(value, format_spec))
    return "".join(rendered)


@dataclass(frozen=True, slots=True)
class CommandBackend:
    """An external CAE backend represented by argv templates, never shell code.

    ``timeout`` bounds a single attempt, which keeps a diverging solver from
    holding a workflow forever. ``retries`` covers the transient failures that
    are common on shared workstations and clusters (license server busy, network
    file system hiccup, GUI-less program racing on a lock file); the command is
    re-launched unchanged, so it must be safe to repeat.

    ``decks`` are input-deck templates rendered into ``cwd`` immediately before
    each launch. Most of the physics an engineer sweeps (angle of attack, Mach,
    turbulence model, boundary layer sizing) is set inside the external program's
    own input file rather than on its command line, so without this the live
    parameters could never reach the solver.
    """

    name: str
    command: tuple[str, ...]
    cwd: Path | None = None
    environment: Mapping[str, str] | None = None
    timeout: float | None = None
    retries: int = 0
    retry_delay: float = 0.0
    decks: tuple["InputDeck", ...] = field(default_factory=tuple)


    def render_command(self, parameters: Mapping[str, Any]) -> tuple[str, ...]:
        return tuple(_render(argument, parameters) for argument in self.command)

    def render_decks(self, parameters: Mapping[str, Any]) -> tuple[Path, ...]:
        """Write every configured input deck into the working directory."""

        directory = self.cwd or Path.cwd()
        return tuple(deck.render_into(directory, parameters) for deck in self.decks)

    def resolve_executable(self) -> str | None:
        """Return the absolute path of the program, or None if it is not found.

        The first token of the command is the program name. A bare name is
        looked up on PATH; a path is checked relative to the working directory.
        """

        program = self.command[0]
        candidate = Path(program)
        if candidate.is_absolute():
            return str(candidate) if candidate.exists() else None
        if len(candidate.parts) > 1:
            resolved = ((self.cwd or Path.cwd()) / candidate).resolve()
            return str(resolved) if resolved.exists() else None
        return which(program)

    def execute(self, parameters: Mapping[str, Any], *, timeout: float | None = None, stdout_path: str | Path | None = None, stderr_path: str | Path | None = None, on_attempt: Callable[[int, BackendResult], None] | None = None) -> BackendResult:
        """Launch the external program, retrying a failed attempt if configured.

        The last attempt's result is returned and its ``attempts`` field reports
        how many launches it took, so a caller can log a flaky backend instead of
        silently hiding it.
        """

        attempts = max(1, self.retries + 1)
        result = self._attempt(parameters, timeout if timeout is not None else self.timeout, stdout_path, stderr_path, 1)
        for attempt in range(2, attempts + 1):
            if result.succeeded:
                break
            if on_attempt is not None:
                on_attempt(attempt - 1, result)
            if self.retry_delay > 0:
                time.sleep(self.retry_delay)
            result = self._attempt(parameters, timeout if timeout is not None else self.timeout, stdout_path, stderr_path, attempt)
        return result

    def _attempt(self, parameters: Mapping[str, Any], timeout: float | None, stdout_path: str | Path | None, stderr_path: str | Path | None, attempt: int) -> BackendResult:
        command = self.render_command(parameters)
        self.render_decks(parameters)
        out_path = Path(stdout_path) if stdout_path is not None else None
        err_path = Path(stderr_path) if stderr_path is not None else None
        if out_path is not None or err_path is not None:
            return self._attempt_streaming(command, out_path, err_path, timeout, attempt)
        started = time.perf_counter()

        try:
            completed = subprocess.run(command, cwd=self.cwd, env=self._environment(), text=True, capture_output=True, check=False, timeout=timeout)
            stdout = completed.stdout
            stderr = completed.stderr
            returncode = completed.returncode
            timed_out = False
        except subprocess.TimeoutExpired as error:
            stdout = error.stdout or ""
            stderr = (error.stderr or "") + f"\nTimed out after {timeout} seconds."
            returncode = 124
            timed_out = True
        duration = time.perf_counter() - started
        return BackendResult(command, returncode, stdout, stderr, duration, None, None, timed_out, attempt)

    def _environment(self) -> dict[str, str] | None:
        return None if self.environment is None else os.environ | dict(self.environment)

    def _attempt_streaming(self, command: tuple[str, ...], out_path: Path | None, err_path: Path | None, timeout: float | None, attempt: int) -> BackendResult:
        """Run the program with its output going straight into the log files.

        A mesher or solver can run for hours, and output buffered until exit is
        useless while waiting. Handing the child process the log file itself lets
        the user ``tail -f`` the run as it happens, with no reader thread and no
        pipe that could deadlock on a chatty solver.
        """

        for path in (out_path, err_path):
            if path is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
        started = time.perf_counter()
        timed_out = False
        with ExitStack() as stack:
            out_file = stack.enter_context(out_path.open("w", encoding="utf-8")) if out_path is not None else stack.enter_context(TemporaryFile("w+", encoding="utf-8"))
            err_file = stack.enter_context(err_path.open("w", encoding="utf-8")) if err_path is not None else stack.enter_context(TemporaryFile("w+", encoding="utf-8"))
            process = subprocess.Popen(command, cwd=self.cwd, env=self._environment(), stdout=out_file, stderr=err_file, text=True)
            try:
                returncode = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                returncode = 124
                timed_out = True
                err_file.write(f"\nTimed out after {timeout} seconds.\n")
        duration = time.perf_counter() - started
        stdout = out_path.read_text(encoding="utf-8") if out_path is not None else ""
        stderr = err_path.read_text(encoding="utf-8") if err_path is not None else ""
        return BackendResult(command, returncode, stdout, stderr, duration, out_path, err_path, timed_out, attempt)




def command_signature(command: tuple[str, ...], parameters: Mapping[str, Any]) -> str:
    payload = {"command": list(command), "parameters": parameters}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()
