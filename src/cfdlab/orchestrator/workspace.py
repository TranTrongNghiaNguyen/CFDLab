"""Case workspaces for complex CAE orchestration runs.

The orchestrator still does no CAD, meshing, or solving. A workspace is only a
portable directory contract where external tools can read rendered inputs, write
artifacts, stream logs, and leave results for later extraction/provenance.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class RunContext:
    """Resolved paths and parameters for one case/node execution."""

    case_root: Path
    parameters: Mapping[str, Any]
    artifacts: Mapping[str, str | Path] = field(default_factory=dict)
    node_id: str | None = None

    @classmethod
    def from_root(cls, case_root: str | Path, parameters: Mapping[str, Any], artifacts: Mapping[str, str | Path] | None = None, node_id: str | None = None) -> "RunContext":
        root = Path(case_root)
        for directory in (root / "inputs", root / "artifacts", root / "logs", root / "results", root / "state"):
            directory.mkdir(parents=True, exist_ok=True)
        return cls(root, parameters, dict(artifacts or {}), node_id)

    @property
    def inputs_dir(self) -> Path:
        return self.case_root / "inputs"

    @property
    def artifacts_dir(self) -> Path:
        return self.case_root / "artifacts"

    @property
    def logs_dir(self) -> Path:
        return self.case_root / "logs"

    @property
    def results_dir(self) -> Path:
        return self.case_root / "results"

    @property
    def state_dir(self) -> Path:
        return self.case_root / "state"

    def artifact_path(self, name: str | Path) -> Path:
        path = Path(name)
        return path if path.is_absolute() else self.artifacts_dir / path

    def template_scope(self) -> dict[str, Any]:
        scope = dict(self.parameters)
        scope["case"] = {
            "root": str(self.case_root),
            "inputs": str(self.inputs_dir),
            "artifacts": str(self.artifacts_dir),
            "logs": str(self.logs_dir),
            "results": str(self.results_dir),
            "state": str(self.state_dir),
            "node": self.node_id or "",
        }
        scope["inputs"] = {"dir": str(self.inputs_dir)}
        scope["logs"] = {"dir": str(self.logs_dir)}
        scope["results"] = {"dir": str(self.results_dir)}
        artifacts = {key: str(self.artifact_path(value)) for key, value in self.artifacts.items()}
        scope["artifacts"] = artifacts | {"dir": str(self.artifacts_dir)}
        return scope


@dataclass(frozen=True, slots=True)
class CaseWorkspace:
    """Create a stable run/case folder hierarchy under a project root."""

    project_root: Path
    run_id: str = "run"
    case_id: str = "case"

    @property
    def case_root(self) -> Path:
        return self.project_root / "runs" / self.run_id / self.case_id

    def context(self, parameters: Mapping[str, Any], artifacts: Mapping[str, str | Path] | None = None, node_id: str | None = None) -> RunContext:
        return RunContext.from_root(self.case_root, parameters, artifacts, node_id)
