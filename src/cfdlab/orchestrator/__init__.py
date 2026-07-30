"""Terminal-first orchestration of external CAE software.

CFDLab launches CAD, meshing, solving, and post-processing programs and passes
parameters to them. It performs no engineering computation itself and owns no
backend. Every program is plugged in through declarative command/templates.
"""

from .aero import AerodynamicSweep, polar_metrics
from .artifacts import ArtifactError, ArtifactState, ArtifactTracker, dataflow_issues, producers, resolve_artifact_scope

from .backend import BackendResult, CommandBackend, command_signature
from .capabilities import BackendProfile, ToolKind, get_profile, list_profiles
from .catalog import BackendPreset, get_preset, list_presets, render_preset_toml
from .config import ProjectConfig, load_project_config
from .convergence import ConvergenceError, GridConvergenceReport, ResidualReport, grid_convergence, residual_converged
from .engine import OrchestrationEngine, RunReport, Stage
from .graph import WorkflowGraph, WorkflowGraphError, WorkflowNode
from .loops import CouplingLoop, LoopCondition, LoopError, LoopIteration, LoopReport, find_loop, run_loop
from .optimize import Evaluation, Objective, OptimizationResult, OptimizeError, coordinate_descent, grid_search
from .plan import PlanError, build_loops, build_metrics, build_overrides, scheduler_workers
from .results import MetricSpec, ResultError, ResultRow, ResultTable, extract_metrics, metrics_from_document
from .scheduler import Case, CaseResult, LocalScheduler, SchedulerError, SlurmOptions, SlurmScheduler, build_cases
from .serialize import dumps
from .state import NodeRecord, StateError, StateStore
from .study import ContinuousFactor, DiscreteFactor, Override, StudyError, apply_override, full_factorial, latin_hypercube, one_at_a_time, random_sample
from .templates import InputDeck, TemplateError, render_decks, render_text
from .watch import AutoReloader, ProjectWatcher
from .workspace import CaseWorkspace, RunContext

__all__ = [
    "AerodynamicSweep", "ArtifactError", "ArtifactState", "ArtifactTracker", "AutoReloader", "BackendPreset", "BackendProfile", "BackendResult",
    "Case", "CaseResult", "CaseWorkspace", "CommandBackend", "ContinuousFactor", "ConvergenceError", "CouplingLoop",
    "DiscreteFactor", "Evaluation", "GridConvergenceReport", "InputDeck", "LocalScheduler", "LoopCondition",
    "LoopError", "LoopIteration", "LoopReport", "MetricSpec",
    "NodeRecord", "Objective", "OptimizationResult", "OptimizeError", "OrchestrationEngine", "Override", "PlanError",
    "ProjectConfig", "ProjectWatcher", "ResidualReport", "ResultError", "ResultRow", "ResultTable",
    "RunContext", "RunReport", "StateError", "StateStore", "SchedulerError", "SlurmOptions", "SlurmScheduler",
    "Stage", "StudyError", "TemplateError", "ToolKind", "WorkflowGraph", "WorkflowGraphError", "WorkflowNode",
    "apply_override", "build_cases", "build_loops", "build_metrics", "build_overrides", "command_signature", "coordinate_descent",
    "dataflow_issues", "dumps", "extract_metrics", "find_loop", "full_factorial", "get_preset", "get_profile",
    "grid_convergence", "grid_search", "latin_hypercube", "list_presets", "list_profiles", "load_project_config",
    "metrics_from_document", "one_at_a_time", "polar_metrics", "producers", "random_sample", "render_decks",
    "render_preset_toml", "render_text", "residual_converged", "resolve_artifact_scope", "run_loop", "scheduler_workers",
]
