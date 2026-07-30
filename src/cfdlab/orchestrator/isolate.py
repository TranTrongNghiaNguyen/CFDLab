"""Give every case of a batch its own directory tree.

Without this, all cases of a sweep launch their programs in the same working
directory, so each solver overwrites the previous one's mesh, history, and
restart files. That forces a batch to run one case at a time and still leaves no
evidence of what any single case actually did.

An isolated case gets a private copy of the input files its commands name and a
private working directory per backend, laid out under the project's ``runs``
folder. The orchestrator still runs no engineering software here; it only decides
which directory each external program is launched in and which input files are
placed there for it to read.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from shutil import copy2
from typing import Any

from .backend import CommandBackend
from .workspace import CaseWorkspace


@dataclass(frozen=True, slots=True)
class CasePlan:
    """Where one case runs and which backends it runs with."""

    root: Path
    backends: Mapping[str, CommandBackend]

    def directory_of(self, backend_name: str | None) -> Path:
        """The directory a backend was launched in, for reading its output files."""

        backend = self.backends.get(backend_name) if backend_name is not None else None
        if backend is None or backend.cwd is None:
            return self.root
        return Path(backend.cwd)


def _relative_cwd(cwd: Path | None, project_root: Path) -> Path:
    """Keep a backend's directory layout, so ``cwd = "solve"`` stays a subfolder."""

    if cwd is None:
        return Path(".")
    try:
        return cwd.relative_to(project_root)
    except ValueError:
        # A cwd outside the project is deliberate (a shared scratch disk, an
        # installed case template). Mapping it under the case root anyway would
        # silently relocate the run, so give it the case root itself.
        return Path(".")


def _stage_inputs(backend: CommandBackend, parameters: Mapping[str, Any], source: Path, target: Path) -> None:
    """Copy the files a command names into the case directory.

    Only relative arguments that already exist as files are copied. That is
    exactly the set an external program would have opened from the original
    directory, so a ``.geo`` source or a hand-written config travels with the
    case while generated output does not.
    """

    for argument in backend.render_command(parameters):
        candidate = Path(argument)
        if candidate.is_absolute() or candidate.parts[:1] == ("..",):
            continue
        origin = source / candidate
        if not origin.is_file():
            continue
        destination = target / candidate
        destination.parent.mkdir(parents=True, exist_ok=True)
        copy2(origin, destination)


def case_backends(backends: Mapping[str, CommandBackend], parameters: Mapping[str, Any], project_root: Path, case_root: Path) -> dict[str, CommandBackend]:
    """Re-point every backend at the case directory and stage its inputs."""

    isolated: dict[str, CommandBackend] = {}
    for name, backend in backends.items():
        target = (case_root / _relative_cwd(backend.cwd, project_root)).resolve()
        target.mkdir(parents=True, exist_ok=True)
        _stage_inputs(backend, parameters, backend.cwd or project_root, target)
        isolated[name] = replace(backend, cwd=target)
    return isolated


def plan_case(backends: Mapping[str, CommandBackend], parameters: Mapping[str, Any], project_root: str | Path, run_id: str, case_id: str) -> CasePlan:
    """Prepare one case's directories and backends under ``runs/<run>/<case>``."""

    root = Path(project_root).resolve()
    workspace = CaseWorkspace(root, run_id, case_id)
    case_root = workspace.case_root
    case_root.mkdir(parents=True, exist_ok=True)
    return CasePlan(case_root, case_backends(backends, parameters, root, case_root))
