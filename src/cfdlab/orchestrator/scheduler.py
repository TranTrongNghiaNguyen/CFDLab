"""Run many cases concurrently, locally or by submitting to a cluster.

Given a base project and a list of overrides (from :mod:`study`), the scheduler
builds one *case* per override and runs them. Two execution strategies are
provided:

* :class:`LocalScheduler` runs cases with a bounded thread pool. External CAE
  programs are separate OS processes, so threads are enough to overlap the waits
  while each program uses its own cores.
* :class:`SlurmScheduler` renders an ``sbatch`` script per case and submits it,
  returning the job IDs. It launches nothing itself beyond the ``sbatch`` call.

The scheduler owns no engineering software; it only re-drives the existing
:class:`~cfdlab.orchestrator.engine.OrchestrationEngine` per case.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
import shlex
import subprocess
from typing import Any

from .backend import CommandBackend
from .engine import OrchestrationEngine, RunReport, Stage
from .isolate import plan_case
from .study import Override, apply_override



class SchedulerError(RuntimeError):
    """Raised when a batch of cases cannot be scheduled."""


@dataclass(frozen=True, slots=True)
class Case:
    """One parameter set to run, identified by a stable index and label."""

    index: int
    override: Override
    parameters: dict[str, Any]

    @property
    def label(self) -> str:
        if not self.override:
            return f"case_{self.index:04d}"
        parts = [f"{path.replace('.', '_')}={value}" for path, value in sorted(self.override.items())]
        return f"case_{self.index:04d}_" + "_".join(parts)


@dataclass(frozen=True, slots=True)
class CaseResult:
    """The outcome of running one case."""

    case: Case
    report: RunReport | None
    error: str | None = None
    directories: Mapping[str, Path] = field(default_factory=dict)

    @property
    def succeeded(self) -> bool:
        return self.error is None and self.report is not None and self.report.succeeded

    def directory_of(self, backend_name: str | None) -> Path | None:
        """Where a backend of this case ran, so its own output files can be read.

        Empty for a batch that was not isolated, in which case the caller falls
        back to the shared project directory.
        """

        if backend_name is None:
            return self.directories.get("")
        return self.directories.get(backend_name, self.directories.get(""))



def build_cases(base_parameters: Mapping[str, Any], overrides: Sequence[Override]) -> list[Case]:
    """Materialize one :class:`Case` per override on top of the base parameters."""

    base = dict(base_parameters)
    return [Case(index, dict(override), apply_override(base, override)) for index, override in enumerate(overrides)]


class LocalScheduler:
    """Runs cases concurrently on the local machine with a thread pool.

    Pass ``project_root`` and ``run_id`` to give every case its own directory
    under ``runs/<run_id>/``. Without isolation the cases share one directory and
    overwrite each other's mesh, history, and restart files, which limits a batch
    to one case at a time and destroys the evidence of what each case did.
    """

    def __init__(self, backends: Mapping[str, CommandBackend], stages: Mapping[Stage, str], max_workers: int = 4, project_root: str | Path | None = None, run_id: str | None = None) -> None:
        if max_workers < 1:
            raise SchedulerError("max_workers must be at least 1.")
        self.backends = dict(backends)
        self.stages = dict(stages)
        self.max_workers = max_workers
        self.project_root = Path(project_root).resolve() if project_root is not None else None
        self.run_id = run_id or "sweep"

    @property
    def isolated(self) -> bool:
        return self.project_root is not None

    def _run_case(self, case: Case) -> CaseResult:
        backends = self.backends
        directories: dict[str, Path] = {}
        try:
            if self.project_root is not None:
                plan = plan_case(self.backends, case.parameters, self.project_root, self.run_id, case.label)
                backends = plan.backends
                directories = {"": plan.root} | {name: plan.directory_of(name) for name in backends}
            engine = OrchestrationEngine(case.parameters, backends, self.stages, project_root=directories.get(""))
            report = engine.run()
        except Exception as error:  # noqa: BLE001 - report per-case, never crash the batch
            return CaseResult(case, None, f"{type(error).__name__}: {error}", directories)
        return CaseResult(case, report, None, directories)


    def run(self, cases: Sequence[Case], on_complete: Callable[[CaseResult], None] | None = None) -> list[CaseResult]:
        if not cases:
            return []
        results: dict[int, CaseResult] = {}
        workers = min(self.max_workers, len(cases))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(self._run_case, case): case for case in cases}
            for future in futures:
                result = future.result()
                results[result.case.index] = result
                if on_complete is not None:
                    on_complete(result)
        return [results[index] for index in sorted(results)]


@dataclass(slots=True)
class SlurmOptions:
    """A subset of common ``sbatch`` directives."""

    partition: str | None = None
    nodes: int = 1
    ntasks: int = 1
    cpus_per_task: int = 1
    time_limit: str | None = None
    account: str | None = None
    extra_directives: tuple[str, ...] = field(default_factory=tuple)

    def directives(self, job_name: str) -> list[str]:
        lines = [f"#SBATCH --job-name={job_name}", f"#SBATCH --nodes={self.nodes}", f"#SBATCH --ntasks={self.ntasks}", f"#SBATCH --cpus-per-task={self.cpus_per_task}"]
        if self.partition:
            lines.append(f"#SBATCH --partition={self.partition}")
        if self.time_limit:
            lines.append(f"#SBATCH --time={self.time_limit}")
        if self.account:
            lines.append(f"#SBATCH --account={self.account}")
        lines.extend(f"#SBATCH {directive}" for directive in self.extra_directives)
        return lines


class SlurmScheduler:
    """Renders and submits one ``sbatch`` script per case.

    Each case runs the configured stages in order via the same rendered commands
    the local engine would use, so the cluster runs exactly what a local run
    would. Submission is done with ``sbatch``; nothing else is launched here.
    """

    def __init__(self, backends: Mapping[str, CommandBackend], stages: Mapping[Stage, str], options: SlurmOptions | None = None, submit: bool = True) -> None:
        self.backends = dict(backends)
        self.stages = dict(stages)
        self.options = options or SlurmOptions()
        self.submit = submit

    def render_script(self, case: Case) -> str:
        lines = ["#!/usr/bin/env bash", *self.options.directives(case.label), "set -e", ""]
        for stage in Stage:
            name = self.stages.get(stage)
            if name is None:
                continue
            command = self.backends[name].render_command(case.parameters)
            lines.append(f"# stage: {stage.value} ({name})")
            lines.append(shlex.join(command))
            lines.append("")
        return "\n".join(lines) + "\n"

    def write_scripts(self, cases: Sequence[Case], directory: str | Path) -> list[Path]:
        target = Path(directory)
        target.mkdir(parents=True, exist_ok=True)
        paths: list[Path] = []
        for case in cases:
            script_path = target / f"{case.label}.sbatch"
            script_path.write_text(self.render_script(case), encoding="utf-8")
            paths.append(script_path)
        return paths

    def submit_all(self, cases: Sequence[Case], directory: str | Path) -> dict[int, str]:
        """Write a script per case and, if ``submit``, call ``sbatch`` on each.

        Returns a mapping of case index to job ID (or to the script path when
        ``submit`` is False, so the batch can be inspected before launching).
        """

        scripts = self.write_scripts(cases, directory)
        job_ids: dict[int, str] = {}
        for case, script in zip(cases, scripts):
            if not self.submit:
                job_ids[case.index] = str(script)
                continue
            completed = subprocess.run(["sbatch", str(script)], text=True, capture_output=True, check=False)
            if completed.returncode != 0:
                raise SchedulerError(f"sbatch failed for {case.label}: {completed.stderr.strip()}")
            job_ids[case.index] = completed.stdout.strip().split()[-1]
        return job_ids
