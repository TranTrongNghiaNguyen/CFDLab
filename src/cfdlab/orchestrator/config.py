"""Declarative TOML configuration for the CAE orchestrator.

CFDLab owns no engineering software. Every backend is described entirely in the
project file as an argument-vector template, so any CAD, meshing, or solving
program can be plugged in or unplugged without changing a line of CFDLab code.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tomllib
from typing import Any

from .artifacts import dataflow_issues
from .backend import CommandBackend
from .engine import Stage
from .graph import WorkflowGraph, WorkflowGraphError, WorkflowNode
from .templates import InputDeck
from .units import ParameterUnits, UnitError, build_units




class ProjectConfigurationError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class ProjectConfig:
    path: Path
    parameters: dict[str, Any]
    backends: dict[str, CommandBackend]
    stages: dict[Stage, str]
    document: dict[str, Any]
    graph: WorkflowGraph | None = None
    units: ParameterUnits = ParameterUnits({})



def _positive_number(value: Any, field: str, name: str) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ProjectConfigurationError(f"Backend '{name}' '{field}' must be a positive number.")
    return float(value)


def _non_negative_int(value: Any, field: str, name: str) -> int:
    if value is None:
        return 0
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ProjectConfigurationError(f"Backend '{name}' '{field}' must be a non-negative integer.")
    return value


def _decks(name: str, spec: dict[str, Any], root: Path) -> tuple[InputDeck, ...]:
    """Parse the optional ``templates`` array of a backend.

    Each entry names a template file and the input file to write next to the
    backend's working directory, e.g. ``{template = "case.cfg.in", output =
    "case.cfg"}``. This is how a live parameter reaches physics that the external
    program reads from its own input deck rather than from argv.
    """

    raw = spec.get("templates")
    if raw is None:
        return ()
    if not isinstance(raw, list) or not all(isinstance(entry, dict) for entry in raw):
        raise ProjectConfigurationError(f"Backend '{name}' 'templates' must be an array of tables.")
    decks: list[InputDeck] = []
    for entry in raw:
        template = entry.get("template")
        output = entry.get("output")
        if not isinstance(template, str) or not template:
            raise ProjectConfigurationError(f"Backend '{name}' template entry needs a string 'template'.")
        if not isinstance(output, str) or not output:
            raise ProjectConfigurationError(f"Backend '{name}' template entry needs a string 'output'.")
        template_path = Path(template)
        if not template_path.is_absolute():
            template_path = (root / template_path).resolve()
        if not template_path.is_file():
            raise ProjectConfigurationError(f"Backend '{name}' template '{template}' does not exist.")
        decks.append(InputDeck(template=template_path, output=output))
    return tuple(decks)


def _backend(name: str, spec: dict[str, Any], root: Path) -> CommandBackend:
    command = spec.get("command")
    if not isinstance(command, list) or not command or not all(isinstance(value, str) for value in command):
        raise ProjectConfigurationError(f"Backend '{name}' needs a non-empty string-array 'command'.")
    working_directory = spec.get("cwd")
    if working_directory is not None and not isinstance(working_directory, str):
        raise ProjectConfigurationError(f"Backend '{name}' 'cwd' must be a string path.")
    environment = spec.get("environment")
    if environment is not None:
        if not isinstance(environment, dict) or not all(isinstance(key, str) and isinstance(value, str) for key, value in environment.items()):
            raise ProjectConfigurationError(f"Backend '{name}' 'environment' must be a string-to-string table.")
    cwd = (root / working_directory).resolve() if isinstance(working_directory, str) else root
    return CommandBackend(
        name,
        tuple(command),
        cwd,
        environment,
        timeout=_positive_number(spec.get("timeout"), "timeout", name),
        retries=_non_negative_int(spec.get("retries"), "retries", name),
        retry_delay=_positive_number(spec.get("retry_delay"), "retry_delay", name) or 0.0,
        decks=_decks(name, spec, root),
    )



def _string_tuple(value: Any, field: str, node_id: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ProjectConfigurationError(f"Node '{node_id}' '{field}' must be a string array.")
    return tuple(value)


def _workflow_graph(document: dict[str, Any], backends: dict[str, CommandBackend]) -> WorkflowGraph | None:
    raw_nodes = document.get("nodes")
    if raw_nodes is None:
        return None
    if not isinstance(raw_nodes, list) or not all(isinstance(node, dict) for node in raw_nodes):
        raise ProjectConfigurationError("'nodes' must be an array of TOML tables.")
    nodes: list[WorkflowNode] = []
    for raw in raw_nodes:
        node_id = raw.get("id")
        stage = raw.get("stage")
        backend = raw.get("backend")
        if not isinstance(node_id, str) or not node_id:
            raise ProjectConfigurationError("Each workflow node needs a non-empty string 'id'.")
        if not isinstance(backend, str) or backend not in backends:
            raise ProjectConfigurationError(f"Node '{node_id}' must name a configured backend.")
        try:
            parsed_stage = Stage(stage)
        except ValueError as error:
            raise ProjectConfigurationError(f"Node '{node_id}' has unknown stage '{stage}'.") from error
        description = raw.get("description", "")
        if not isinstance(description, str):
            raise ProjectConfigurationError(f"Node '{node_id}' 'description' must be a string.")
        nodes.append(
            WorkflowNode(
                id=node_id,
                stage=parsed_stage,
                backend=backend,
                depends_on=_string_tuple(raw.get("depends_on"), "depends_on", node_id),
                consumes=_string_tuple(raw.get("consumes"), "consumes", node_id),
                produces=_string_tuple(raw.get("produces"), "produces", node_id),
                watches=_string_tuple(raw.get("watches"), "watches", node_id),
                description=description,
            )
        )
    try:
        graph = WorkflowGraph(nodes)
        graph.topological_order()
    except WorkflowGraphError as error:
        raise ProjectConfigurationError(str(error)) from error
    # A consumed artifact whose producer is not a declared dependency is a real
    # defect: the pipeline looks fine while a stale file happens to exist, then
    # feeds garbage to the solver on a clean workspace or a parallel run.
    issues = dataflow_issues(graph.nodes)
    if issues:
        raise ProjectConfigurationError(" ".join(issues))
    return graph


def load_project_config(path: str | Path) -> ProjectConfig:
    project_path = Path(path).resolve()
    try:
        with project_path.open("rb") as config_file:
            document = tomllib.load(config_file)
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise ProjectConfigurationError(f"Cannot load {project_path}: {error}") from error
    parameters = document.get("parameters", {})
    specs = document.get("backends", {})
    if not isinstance(parameters, dict) or not isinstance(specs, dict):
        raise ProjectConfigurationError("'parameters' and 'backends' must be TOML tables.")
    if not all(isinstance(name, str) and isinstance(spec, dict) for name, spec in specs.items()):
        raise ProjectConfigurationError("Each backend must be a TOML table.")
    backends = {name: _backend(name, spec, project_path.parent) for name, spec in specs.items()}
    graph = _workflow_graph(document, backends)
    stages: dict[Stage, str] = {}
    for stage in Stage:
        name = document.get("workflow", {}).get(stage.value)
        if name is not None:
            if not isinstance(name, str) or name not in backends:
                raise ProjectConfigurationError(f"Workflow '{stage.value}' must name a configured backend.")
            stages[stage] = name
    if graph is not None:
        for node in graph.nodes:
            stages.setdefault(node.stage, node.backend)
    if not stages:
        raise ProjectConfigurationError("Configure at least one workflow stage or graph node.")
    try:
        units = build_units(document)
    except UnitError as error:
        raise ProjectConfigurationError(str(error)) from error
    return ProjectConfig(project_path, parameters, backends, stages, document, graph, units)
