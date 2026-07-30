"""Interactive terminal interface for a live CAE project.

The user types parameters; CFDLab passes them to the plugged-in CAD, meshing,
solving, and post-processing programs and re-runs only the stages affected by
each change. CFDLab performs no engineering computation itself.
"""

from __future__ import annotations

import argparse
import json
import shlex
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any


from .artifacts import ArtifactError
from .backend import BackendConfigurationError
from .catalog import list_presets, render_preset_toml
from .config import load_project_config
from .engine import Stage
from .templates import TemplateError
from .units import UnitError, is_unit



from .convergence import ConvergenceError, grid_convergence
from .loops import LoopError, find_loop, run_loop
from .optimize import OptimizeError, coordinate_descent, grid_search
from .plan import PlanError, build_loops, build_metrics, build_optimize, build_overrides, build_refinement, scheduler_workers
from .results import ResultTable
from .scheduler import LocalScheduler, build_cases
from .serialize import dumps
from .watch import AutoReloader, ProjectWatcher

_HELP = """commands:
  run [cad|mesh|solve|post ...]   run dirty stages, or the named stages
  run -j N [...]                  run with N concurrent workers per graph wave
  resume [-j N]                   continue an interrupted run; keep finished work
  loop [id]                       iterate a [[loops]] group: FSI/CHT or transient
  history [node]                  show recorded provenance for finished nodes


  set group.name VALUE            update a parameter (JSON value); dependents re-run
  show [group.name]               print all parameters, or one value
  params                          print the full parameter tree
  backends                        show which program serves each stage/node
  graph                           show graph nodes and dependencies
  artifacts                       show declared input/output artifacts
  status                          show which stages/nodes are dirty
  doctor                          check that each plugged-in program is found
  units                           show declared units and flag out-of-range values
  presets                         list built-in backend command presets
  preset NAME                     print a TOML snippet for one backend preset
  sweep [out.csv]                 run the [study] batch and save metrics to CSV
  converge [out.csv]              run the [refinement] grids and report GCI
  optimize [out.csv]              drive the [optimize] loop toward the best design
  save                            write live parameters back to the project file
  autoreload [on|off]             background hot-reload while you keep typing
  watch                           hot-reload in the foreground until Ctrl+C
  help                            show this message
  exit | quit                     leave the orchestrator"""


def _parse_value(value: str) -> Any:
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


def _entered_value(watcher: ProjectWatcher, path: str, tokens: list[str]) -> Any:
    """Interpret ``set path VALUE [unit]``, converting to the declared unit.

    Typing ``set geometry.chord 250 mm`` on a project whose chord is declared in
    metres must reach the CAD program as 0.25, and ``250 deg`` must be refused
    rather than quietly treated as a length.
    """

    units = watcher.config.units
    if len(tokens) >= 2 and is_unit(tokens[-1]):
        head = _parse_value(" ".join(tokens[:-1]))
        if isinstance(head, (int, float)) and not isinstance(head, bool):
            # A recognised unit is honoured even when the parameter is not
            # declared, because coerce then says so instead of storing the
            # number and the unit together as a meaningless string.
            return units.coerce(path, head, tokens[-1])
    return _parse_value(" ".join(tokens))



def _print_report(report) -> None:
    if report.skipped:
        print("up to date, not re-run: " + ", ".join(report.skipped))
    if not report.results:
        print("nothing to run; all stages are up to date.")
        return
    for stage, result in report.results.items():
        label = stage.value if isinstance(stage, Stage) else stage
        status = "ok" if result.succeeded else f"failed ({result.returncode})"
        if result.timed_out:
            status = "timed out"
        detail = f" after {result.attempts} attempts" if result.attempts > 1 else ""
        print(f"[{label}] {status}{detail}: {shlex.join(result.command)}")
        if result.stdout:
            print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
        if result.stderr:
            print(result.stderr, end="" if result.stderr.endswith("\n") else "\n")


def _history(watcher: ProjectWatcher, node_id: str | None = None) -> None:
    """Show what actually ran, so a result can be traced to its command."""

    records = [record for record in watcher.engine.state.records() if node_id is None or record.node_id == node_id]
    if not records:
        print("no recorded runs yet." if node_id is None else f"no recorded run for '{node_id}'.")
        return
    for record in records:
        duration = "-" if record.duration_seconds is None else f"{record.duration_seconds:.2f}s"
        print(f"{record.node_id:16} {record.status:9} rc={record.returncode} {duration} at {record.finished_at or '-'}")
        if record.command:
            print(f"  command: {shlex.join(record.command)}")
        for name, entry in (record.outputs or {}).items():
            digest = "missing" if not isinstance(entry, dict) else str(entry.get("digest", ""))[:12]
            print(f"  produced {name}: {digest}")


def _run(watcher: ProjectWatcher, tokens: list[str]) -> None:
    """Parse ``run [-j N] [stages...]`` and report a broken artifact contract."""

    workers = 1
    rest = list(tokens[1:])
    if rest and rest[0] in {"-j", "--workers"}:
        if len(rest) < 2 or not rest[1].isdigit() or int(rest[1]) < 1:
            print("usage: run -j N [stage ...]")
            return
        workers = int(rest[1])
        rest = rest[2:]
    try:
        stages = None if not rest else [Stage(token) for token in rest]
    except ValueError as error:
        print(f"unknown stage: {error}")
        return
    try:
        report = watcher.engine.run_dirty(workers=workers) if stages is None else watcher.engine.run(stages, workers=workers)
    except ArtifactError as error:
        print(f"artifact contract violated: {error}")
        return
    except (BackendConfigurationError, TemplateError) as error:
        # A bad placeholder is a normal editing mistake. Reporting it and keeping
        # the prompt alive matters more than a traceback, because the session
        # holds the live parameter state the user has been building up.
        print(f"cannot run: {error}")
        return
    _print_report(report)


def _resume(watcher: ProjectWatcher, tokens: list[str]) -> None:
    """Continue an interrupted run rather than starting the pipeline over.

    A fresh session assumes nothing is done, which would re-mesh before a solve
    that only needs restarting. This asks the state file what is actually stale
    and runs only that, plus everything downstream of it.
    """

    workers = 1
    rest = list(tokens[1:])
    if rest and rest[0] in {"-j", "--workers"}:
        if len(rest) < 2 or not rest[1].isdigit() or int(rest[1]) < 1:
            print("usage: resume [-j N]")
            return
        workers = int(rest[1])
        rest = rest[2:]
    if rest:
        print("usage: resume [-j N]")
        return
    if watcher.engine.graph is None:
        print("resume needs a [[nodes]] graph; a legacy [workflow] project has no per-node record.")
        return
    stale = watcher.engine.stale_nodes()
    if not stale:
        print("nothing to resume; every node's recorded work still matches the project.")
        return
    print("resuming from: " + ", ".join(stale))
    try:
        report = watcher.engine.resume(workers=workers)
    except ArtifactError as error:
        print(f"artifact contract violated: {error}")
        return
    except (BackendConfigurationError, TemplateError) as error:
        print(f"cannot resume: {error}")
        return
    _print_report(report)


def _coupling_loop(watcher: ProjectWatcher, tokens: list[str]) -> int:
    """Run a `[[loops]]` group repeatedly: two-way coupling or transient marching.

    Each pass launches the same external programs again — fluid, data transfer,
    structure — and the stop decision is read from the number the coupling tool
    wrote. CFDLab interpolates nothing between the two meshes and computes no
    interface residual; preCICE, System Coupling, or MpCCI does that work and
    reports it, and this function only decides whether to go around again.
    """

    try:
        loops = build_loops(watcher.config.document)
    except PlanError as error:
        print(f"cannot loop: {error}")
        return 1
    if not loops:
        print("no [[loops]] configured; add one to run a coupling or transient loop.")
        return 1
    try:
        loop = find_loop(loops, tokens[1]) if len(tokens) > 1 else loops[0]
    except LoopError as error:
        print(f"cannot loop: {error}")
        return 1
    engine = watcher.engine
    if engine.graph is None:
        print("cannot loop: iterative loops need a [[nodes]] graph.")
        return 1
    directory = _solve_directory(engine)
    kind = f"marching {loop.max_iterations} step(s)" if loop.marches else f"until {loop.until.describe()} (max {loop.max_iterations})"
    print(f"loop '{loop.id}': {', '.join(loop.nodes)} — {kind}")
    texts: dict[int, str] = {}

    def run_iteration(index: int) -> bool:
        # A counter lets the input deck of each program know which pass this is,
        # which is how a transient march advances its time step.
        if loop.counter is not None:
            engine.update_parameter(loop.counter, index)
        try:
            report = engine.run_iteration(loop.nodes)
        except ArtifactError as error:
            print(f"  [{index}] artifact contract violated: {error}")
            return False
        except (BackendConfigurationError, TemplateError, ValueError) as error:
            print(f"  [{index}] cannot run: {error}")
            return False
        texts[index] = "\n".join(result.stdout for result in report.results.values())
        if not report.succeeded:
            print(f"  [{index}] FAILED: " + ", ".join(report.failed_nodes))
        return report.succeeded

    def read_value(index: int) -> float | None:
        spec = loop.until.metric
        raw = spec.extract_from_directory(directory) if spec.column is not None else spec.extract(texts.get(index, ""))
        if raw is None:
            return None
        value = float(raw)
        print(f"  [{index}] {spec.name} = {value:.6g}")
        return value

    report = run_loop(loop, run_iteration, read_value)
    print(f"{'converged' if report.converged else 'NOT converged'}: {report.reason}")
    print(f"performed {report.performed} iteration(s)")
    if not loop.marches and any(value is not None for value in report.values):
        history = ", ".join("-" if value is None else f"{value:.4g}" for value in report.values)
        print(f"{loop.until.metric.name} history: {history}")
    return 0 if report.converged else 1


def _lookup(parameters: dict[str, Any], path: str) -> Any:

    value: Any = parameters
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise KeyError(path)
        value = value[part]
    return value


def _print_parameters(parameters: dict[str, Any]) -> None:
    print(dumps({"parameters": parameters}).rstrip("\n") or "(no parameters)")


def _print_status(watcher: ProjectWatcher) -> None:
    if watcher.engine.graph is not None:
        dirty_nodes = watcher.engine.dirty_nodes
        for node in watcher.engine.graph.topological_order():
            marker = "dirty" if node.id in dirty_nodes else "up to date"
            print(f"{node.id} ({node.stage.value}): {marker}")
        return
    dirty = watcher.engine.dirty
    for stage in Stage:
        if stage in watcher.engine.stages:
            marker = "dirty" if stage in dirty else "up to date"
            print(f"{stage.value}: {marker}")


def _graph(watcher: ProjectWatcher) -> None:
    if watcher.engine.graph is None:
        print("project uses legacy [workflow] stages; no [[nodes]] graph configured.")
        return
    for node in watcher.engine.graph.topological_order():
        deps = ", ".join(node.depends_on) if node.depends_on else "-"
        print(f"{node.id:16} stage={node.stage.value:5} backend={node.backend:16} depends_on={deps}")


def _artifacts(watcher: ProjectWatcher) -> None:
    if watcher.engine.graph is None:
        print("project uses legacy [workflow] stages; no node artifacts configured.")
        return
    for node in watcher.engine.graph.topological_order():
        consumes = ", ".join(node.consumes) if node.consumes else "-"
        produces = ", ".join(node.produces) if node.produces else "-"
        print(f"{node.id}: consumes=[{consumes}] produces=[{produces}]")


def _doctor(watcher: ProjectWatcher) -> None:
    for stage in Stage:
        name = watcher.engine.stages.get(stage)
        if name is None:
            continue
        backend = watcher.engine.backends[name]
        resolved = backend.resolve_executable()
        location = resolved if resolved is not None else "NOT FOUND on PATH"
        mark = "ok" if resolved is not None else "missing"
        print(f"[{stage.value}] {name} -> {backend.command[0]} ({mark}: {location})")
    # A missing program fails loudly on the first run; a parameter in the wrong
    # unit does not fail at all, so it belongs in the same pre-flight check.
    for issue in watcher.config.units.issues(watcher.engine.parameters):
        print(f"[units] {issue}")


def _units(watcher: ProjectWatcher) -> None:
    """Show each declared parameter with its unit, range, and live value."""

    units = watcher.config.units
    if not units.declared:
        print("no [units] declared. Add e.g. \"solve.aoa\" = { unit = \"deg\", min = -20, max = 20 }")
        return
    for path in units.declared:
        spec = units.spec(path)
        try:
            value = _lookup(watcher.engine.parameters, path)
        except KeyError:
            value = "(not set)"
        bounds = ""
        if spec.minimum is not None or spec.maximum is not None:
            low = "-inf" if spec.minimum is None else f"{spec.minimum:g}"
            high = "+inf" if spec.maximum is None else f"{spec.maximum:g}"
            bounds = f"  [{low}, {high}]"
        print(f"{path} = {value} {spec.unit}{bounds}")
    for issue in units.issues(watcher.engine.parameters):
        print(f"  ! {issue}")


def _save(watcher: ProjectWatcher) -> None:
    document = dict(watcher.config.document)
    document["parameters"] = watcher.engine.parameters
    watcher.path.write_text(dumps(document), encoding="utf-8")
    watcher.mark_saved()
    print(f"saved parameters to {watcher.path}")


def _run_id() -> str:
    """A sortable folder name so repeated sweeps do not overwrite each other."""

    return datetime.now().strftime("sweep-%Y%m%d-%H%M%S")


def _solve_directory(engine) -> Path:

    """Where the solver leaves its output files.

    A column metric names a file such as ``history.csv`` relative to the program
    that wrote it, which is the solve backend's working directory. Falling back
    to the project root keeps a project without a solve stage working.
    """

    name = engine.stages.get(Stage.SOLVE)
    backend = engine.backends.get(name) if name is not None else None
    if backend is not None and backend.cwd is not None:
        return Path(backend.cwd)
    return Path(engine.project_root)


def _sweep(watcher: ProjectWatcher, output: str | Path = "sweep.csv", run_id: str | None = None) -> int:
    """Run the [study] batch in parallel, extract [[metrics]], write a CSV.

    Metrics come from two places: a ``pattern`` metric scrapes the combined
    stdout of every stage, while a ``source``/``column`` metric reads the CSV
    history file the solver wrote in its working directory. Coefficients should
    prefer the file, because console tables are formatted for humans.

    Every case runs in its own directory under ``runs/<run_id>/``, so the cases
    cannot overwrite each other's mesh, history, or restart files and each row's
    numbers are read from that case's own output.
    """

    try:
        overrides = build_overrides(watcher.config.document)
        metrics = build_metrics(watcher.config.document)
        workers = scheduler_workers(watcher.config.document)
    except PlanError as error:
        print(f"cannot sweep: {error}")
        return 1
    engine = watcher.engine
    cases = build_cases(engine.parameters, overrides)
    solve_backend = engine.stages.get(Stage.SOLVE)
    scheduler = LocalScheduler(engine.backends, engine.stages, max_workers=workers, project_root=engine.project_root, run_id=run_id or _run_id())
    print(f"running {len(cases)} case(s) on {min(workers, len(cases))} worker(s) in {scheduler.run_id}/...")

    def report_case(result) -> None:
        status = "ok" if result.succeeded else "FAILED"
        print(f"  [{result.case.index + 1}/{len(cases)}] {result.case.label}: {status}")
        if result.error is not None:
            print(f"      {result.error}")

    def stdout_of(result) -> str:
        if result.report is None:
            return ""
        return "\n".join(stage_result.stdout for stage_result in result.report.results.values())

    results = scheduler.run(cases, on_complete=report_case)
    table = ResultTable()
    for result in sorted(results, key=lambda item: item.case.index):
        directory = result.directory_of(solve_backend) or _solve_directory(engine)
        table.add_case(result.case.label, result.case.parameters, stdout_of(result), metrics, result.succeeded, directory)

    path = table.write_csv(output)
    failures = sum(1 for result in results if not result.succeeded)
    print(f"wrote {len(results)} row(s) to {path}" + (f"; {failures} case(s) failed." if failures else "."))
    return 0 if failures == 0 else 1


def _converge(watcher: ProjectWatcher, output: str | Path = "convergence.csv") -> int:
    """Run the [refinement] grids, then report the observed order and GCI.

    A coefficient from a single mesh is not a result until the mesh is shown to
    be fine enough. This runs the same case on three systematically refined
    grids, each in its own directory, and applies Roache's Richardson/GCI
    procedure to the chosen metric. CFDLab does no meshing or solving here; it
    only varies one sizing parameter and reads back the numbers.
    """

    try:
        plan = build_refinement(watcher.config.document)
        metrics = build_metrics(watcher.config.document)
    except PlanError as error:
        print(f"cannot converge: {error}")
        return 1
    if not any(spec.name == plan.metric for spec in metrics):
        print(f"cannot converge: no [[metrics]] entry named '{plan.metric}'.")
        return 1
    engine = watcher.engine
    cases = build_cases(engine.parameters, plan.overrides())
    solve_backend = engine.stages.get(Stage.SOLVE)
    # The grids must be run one at a time only if the user asked for that; each
    # grid already has its own directory, so concurrency is safe here.
    scheduler = LocalScheduler(engine.backends, engine.stages, max_workers=scheduler_workers(watcher.config.document), project_root=engine.project_root, run_id=datetime.now().strftime("converge-%Y%m%d-%H%M%S"))
    print(f"refining {plan.path}: {', '.join(str(size) for size in plan.sizes)} (ratio {plan.ratio:.3g})")

    def report_case(result) -> None:
        status = "ok" if result.succeeded else "FAILED"
        print(f"  [{result.case.index + 1}/{len(cases)}] {result.case.label}: {status}")
        if result.error is not None:
            print(f"      {result.error}")

    results = sorted(scheduler.run(cases, on_complete=report_case), key=lambda item: item.case.index)
    table = ResultTable()
    for result in results:
        text = "" if result.report is None else "\n".join(stage.stdout for stage in result.report.results.values())
        directory = result.directory_of(solve_backend) or _solve_directory(engine)
        table.add_case(result.case.label, result.case.parameters, text, metrics, result.succeeded, directory)
    path = table.write_csv(output)
    print(f"wrote {len(results)} grid(s) to {path}")

    values = [row.metrics.get(plan.metric) for row in table.rows]
    if any(value is None for value in values) or not all(result.succeeded for result in results):
        print(f"cannot assess grid convergence: '{plan.metric}' is missing for at least one grid.")
        return 1
    coarse, medium, fine = (float(value) for value in values)
    try:
        report = grid_convergence(fine, medium, coarse, plan.ratio, plan.safety_factor)
    except ConvergenceError as error:
        print(f"cannot assess grid convergence: {error}")
        return 1
    print(f"{plan.metric}: coarse={coarse:.6g} medium={medium:.6g} fine={fine:.6g}")
    print(f"observed order p = {report.observed_order:.3f}")
    print(f"extrapolated {plan.metric} (zero grid spacing) = {report.extrapolated_value:.6g}")
    print(f"GCI fine = {report.gci_fine * 100:.3f}%   GCI medium = {report.gci_medium * 100:.3f}%")
    verdict = "in the asymptotic range" if report.in_asymptotic_range else "NOT in the asymptotic range; refine further"
    print(f"asymptotic ratio = {report.asymptotic_ratio:.3f} ({verdict})")
    return 0


def _optimize(watcher: ProjectWatcher, output: str | Path = "optimize.csv") -> int:
    """Drive the [optimize] loop: pick a design, run it, read the metric, repeat.

    This is the closed loop an engineer actually wants: the optimizer proposes a
    design, the plugged-in CAD/mesh/solve programs evaluate it in their own case
    directory, and the extracted metric decides the next design. CFDLab supplies
    no gradients and no physics; it only chooses which design to try next.
    """

    try:
        plan = build_optimize(watcher.config.document)
        metrics = build_metrics(watcher.config.document)
    except PlanError as error:
        print(f"cannot optimize: {error}")
        return 1
    if not any(spec.name == plan.metric for spec in metrics):
        print(f"cannot optimize: no [[metrics]] entry named '{plan.metric}'.")
        return 1
    engine = watcher.engine
    solve_backend = engine.stages.get(Stage.SOLVE)
    scheduler = LocalScheduler(engine.backends, engine.stages, max_workers=1, project_root=engine.project_root, run_id=datetime.now().strftime("optimize-%Y%m%d-%H%M%S"))
    table = ResultTable()
    goal = "maximize" if plan.maximize else "minimize"
    print(f"{goal} {plan.metric} by {plan.method} in {scheduler.run_id}/")

    def objective(design) -> float:
        # Numbering each trial keeps its directory distinct even when the
        # optimizer revisits a design it has already tried, so one evaluation
        # never reads the leftover output of another.
        case = replace(build_cases(engine.parameters, [design])[0], index=len(table.rows))
        label = case.label
        result = scheduler.run([case])[0]
        text = "" if result.report is None else "\n".join(stage.stdout for stage in result.report.results.values())
        directory = result.directory_of(solve_backend) or _solve_directory(engine)
        row = table.add_case(label, case.parameters, text, metrics, result.succeeded, directory)
        value = row.metrics.get(plan.metric)
        if not result.succeeded or value is None:
            # A failed design must not look attractive, so it is costed as the
            # worst possible outcome rather than silently skipped.
            print(f"  {label}: FAILED, treated as infeasible")
            return float("inf") if not plan.maximize else float("-inf")
        print(f"  {label}: " + ", ".join(f"{path}={design[path]:g}" for path in sorted(design)) + f" -> {plan.metric}={float(value):.6g}")
        return float(value)

    try:
        if plan.method == "grid_search":
            report = grid_search(objective, plan.discrete, maximize=plan.maximize)
        else:
            report = coordinate_descent(objective, plan.continuous, initial_step=plan.initial_step, min_step=plan.min_step, max_iterations=plan.max_evaluations, maximize=plan.maximize)
    except OptimizeError as error:
        print(f"cannot optimize: {error}")
        return 1
    path = table.write_csv(output)
    print(f"wrote {len(table.rows)} evaluation(s) to {path}")
    if report.best_cost in {float("inf"), float("-inf")}:
        print("every design failed; no best design to report.")
        return 1
    best = ", ".join(f"{key}={value:g}" for key, value in sorted(report.best_design.items()))
    print(f"best design: {best}")
    print(f"best {plan.metric} = {report.best_cost:.6g} after {report.evaluations} evaluation(s)")
    return 0


def _drain_autoreload(reloader: AutoReloader) -> None:
    """Print whatever the background reloader ran while the user was typing."""

    reports, errors = reloader.drain()
    for message in errors:
        print(f"\n[autoreload] cannot reload project: {message}")
    for report in reports:
        print("\n[autoreload] project file changed; re-ran affected stages:")
        _print_report(report)


def _autoreload(reloader: AutoReloader, tokens: list[str]) -> None:
    argument = tokens[1].lower() if len(tokens) > 1 else "status"
    if argument in {"on", "start"}:
        reloader.start()
        print("autoreload on.")
    elif argument in {"off", "stop"}:
        reloader.stop()
        print("autoreload off.")
    elif argument == "status":
        print(f"autoreload is {'on' if reloader.running else 'off'}.")
    else:
        print("usage: autoreload [on|off]")


def repl(watcher: ProjectWatcher, autoreload: bool = True) -> int:
    print("CFDLab CAE Orchestrator. Type 'help' for commands.")
    reloader = AutoReloader(watcher)
    if autoreload:
        reloader.start()
        print(f"autoreload on: saving {watcher.path} re-runs the affected stages.")
    try:
        return _loop(watcher, reloader)
    finally:
        reloader.stop()


def _loop(watcher: ProjectWatcher, reloader: AutoReloader) -> int:
    while True:
        _drain_autoreload(reloader)
        try:
            tokens = shlex.split(input("cfdlab> "))
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not tokens:
            continue
        command = tokens[0]
        if command in {"quit", "exit"}:
            return 0
        # Hold the lock so a background reload never runs mid-command.
        with watcher.lock:
            _drain_autoreload(reloader)
            _dispatch(watcher, reloader, tokens)



def _dispatch(watcher: ProjectWatcher, reloader: AutoReloader, tokens: list[str]) -> None:
    command = tokens[0]
    if command == "help":
        print(_HELP)
    elif command == "backends":
        if watcher.engine.graph is not None:
            for node in watcher.engine.graph.topological_order():
                print(f"{node.id} ({node.stage.value}): {node.backend}")
        else:
            for stage in Stage:
                if stage in watcher.engine.stages:
                    print(f"{stage.value}: {watcher.engine.stages[stage]}")
    elif command == "graph":
        _graph(watcher)
    elif command == "artifacts":
        _artifacts(watcher)
    elif command == "status":
        _print_status(watcher)
    elif command == "doctor":
        _doctor(watcher)
    elif command == "units":
        _units(watcher)
    elif command == "presets":
        for preset in list_presets():
            print(f"{preset.name:22} {preset.stage:5} {preset.description}")
    elif command == "preset" and len(tokens) == 2:
        try:
            print(render_preset_toml(tokens[1]).rstrip())
        except KeyError as error:
            print(error)
    elif command in {"params"}:
        _print_parameters(watcher.engine.parameters)
    elif command == "show":
        if len(tokens) == 1:
            _print_parameters(watcher.engine.parameters)
        else:
            try:
                print(json.dumps(_lookup(watcher.engine.parameters, tokens[1])))
            except KeyError:
                print(f"no parameter '{tokens[1]}'.")
    elif command == "save":
        _save(watcher)
    elif command == "sweep":
        _sweep(watcher, tokens[1] if len(tokens) > 1 else "sweep.csv")
    elif command == "converge":
        _converge(watcher, tokens[1] if len(tokens) > 1 else "convergence.csv")
    elif command == "optimize":
        _optimize(watcher, tokens[1] if len(tokens) > 1 else "optimize.csv")
    elif command == "run":
        _run(watcher, tokens)
    elif command == "resume":
        _resume(watcher, tokens)
    elif command == "loop":
        _coupling_loop(watcher, tokens)

    elif command == "history":
        _history(watcher, tokens[1] if len(tokens) > 1 else None)
    elif command == "autoreload":
        _autoreload(reloader, tokens)
    elif command == "set" and len(tokens) >= 3:
        try:
            value = _entered_value(watcher, tokens[1], tokens[2:])
        except UnitError as error:
            print(f"cannot set parameter: {error}")
            return
        spec = watcher.config.units.spec(tokens[1])
        issue = spec.issue(value) if spec is not None else None
        if issue is not None:
            # Launching the solver on a value the project itself declared
            # impossible would burn the run for nothing.
            print(f"cannot set parameter: {issue}")
            return
        try:
            invalidated = watcher.engine.update_parameter(tokens[1], value)
        except ValueError as error:
            print(f"cannot set parameter: {error}")
            return
        if invalidated:
            print("invalidated: " + ", ".join(stage.value for stage in sorted(invalidated, key=lambda item: item.value)))
        else:
            print("no change.")
        _print_report(watcher.engine.run_dirty())
    elif command == "watch":

        print(f"Watching {watcher.path}; press Ctrl+C to return to the prompt.")
        try:
            for report in watcher.watch():
                _print_report(report)
        except KeyboardInterrupt:
            print()
    else:
        print("Unknown command. Type 'help'.")



def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a hot-reloading CAE orchestration project.")
    parser.add_argument("project", type=Path)
    parser.add_argument("--run", action="store_true", help="Run configured stages once, then exit")
    parser.add_argument("--resume", action="store_true", help="Continue an interrupted run, keeping finished work, then exit")
    parser.add_argument("--loop", nargs="?", const="", metavar="ID", help="Iterate a [[loops]] group (FSI/CHT or transient), then exit")

    parser.add_argument("--doctor", action="store_true", help="Check that each plugged-in program is found, then exit")
    parser.add_argument("--sweep", nargs="?", const="sweep.csv", metavar="OUT.CSV", help="Run the [study] batch, write metrics to CSV, then exit")
    parser.add_argument("--converge", nargs="?", const="convergence.csv", metavar="OUT.CSV", help="Run the [refinement] grids, report GCI, then exit")
    parser.add_argument("--optimize", nargs="?", const="optimize.csv", metavar="OUT.CSV", help="Run the [optimize] loop, report the best design, then exit")
    arguments = parser.parse_args(argv)
    watcher = ProjectWatcher(load_project_config(arguments.project))
    if arguments.doctor:
        _doctor(watcher)
        return 0
    if arguments.sweep is not None:
        return _sweep(watcher, arguments.sweep)
    if arguments.converge is not None:
        return _converge(watcher, arguments.converge)
    if arguments.optimize is not None:
        return _optimize(watcher, arguments.optimize)
    if arguments.loop is not None:
        return _coupling_loop(watcher, ["loop", arguments.loop] if arguments.loop else ["loop"])
    if arguments.resume:
        _resume(watcher, ["resume"])
        return 0
    if arguments.run:
        _print_report(watcher.engine.run_dirty())
        return 0
    return repl(watcher)


if __name__ == "__main__":
    raise SystemExit(main())
