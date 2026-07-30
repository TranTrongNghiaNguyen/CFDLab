"""Artifact contracts between external CAE workflow nodes.

An *artifact* is a file that one external program writes and another reads: a
STEP body from CAD, a mesh from the mesher, a solution field from the solver.
CFDLab never opens these files to do engineering work; it only tracks them so it
can decide whether a node must run again, prove that a delegated program really
produced what it promised, and check that the declared data flow is consistent.

Two levels of change detection are provided:

* cheap ``stat`` metadata (mtime and size) for fast polling;
* a content digest for correctness, because a rewritten-but-identical file
  should not trigger an expensive re-solve, and a same-size-same-mtime edit
  should not be missed.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
import hashlib

from .graph import WorkflowNode

_DIGEST_CHUNK = 1 << 20


class ArtifactError(RuntimeError):
    """Raised when a node's declared file contract is not satisfied."""


@dataclass(frozen=True, slots=True)
class ArtifactState:
    """What the orchestrator knows about one artifact file right now."""

    name: str
    path: Path
    exists: bool
    size: int | None = None
    mtime_ns: int | None = None
    digest: str | None = None

    def as_record(self) -> dict[str, object] | None:
        if not self.exists:
            return None
        return {"size": self.size, "mtime_ns": self.mtime_ns, "digest": self.digest}


class ArtifactTracker:
    """Checks and fingerprints the file contract around a delegated backend call."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).resolve()

    def path(self, artifact: str | Path) -> Path:
        candidate = Path(artifact)
        return candidate if candidate.is_absolute() else self.root / candidate

    def digest(self, artifact: str | Path) -> str | None:
        """Return the SHA-256 of an artifact's bytes, or None if it is absent.

        Directories are summarised by digesting the sorted relative paths and
        contents of the files inside, so OpenFOAM-style case folders can be used
        as artifacts too.
        """

        path = self.path(artifact)
        if not path.exists():
            return None
        hasher = hashlib.sha256()
        if path.is_dir():
            for child in sorted(item for item in path.rglob("*") if item.is_file()):
                hasher.update(str(child.relative_to(path)).encode("utf-8"))
                hasher.update(self._file_digest(child).encode("ascii"))
            return hasher.hexdigest()
        return self._file_digest(path)

    @staticmethod
    def _file_digest(path: Path) -> str:
        hasher = hashlib.sha256()
        with path.open("rb") as handle:
            while chunk := handle.read(_DIGEST_CHUNK):
                hasher.update(chunk)
        return hasher.hexdigest()

    def state(self, artifact: str | Path, *, with_digest: bool = True) -> ArtifactState:
        path = self.path(artifact)
        if not path.exists():
            return ArtifactState(str(artifact), path, False)
        stat = path.stat()
        digest = self.digest(artifact) if with_digest else None
        return ArtifactState(str(artifact), path, True, stat.st_size, stat.st_mtime_ns, digest)

    def fingerprint(self, artifacts: Iterable[str | Path], *, with_digest: bool = True) -> dict[str, dict[str, object] | None]:
        """Map each artifact name to a comparable record (None when missing)."""

        return {str(artifact): self.state(artifact, with_digest=with_digest).as_record() for artifact in artifacts}

    def missing_inputs(self, node: WorkflowNode) -> tuple[Path, ...]:
        return tuple(path for path in (self.path(artifact) for artifact in node.consumes) if not path.exists())

    def missing_outputs(self, node: WorkflowNode) -> tuple[Path, ...]:
        return tuple(path for path in (self.path(artifact) for artifact in node.produces) if not path.exists())

    def empty_outputs(self, node: WorkflowNode) -> tuple[Path, ...]:
        """Outputs that exist but are empty, which usually means a silent failure."""

        empty: list[Path] = []
        for artifact in node.produces:
            path = self.path(artifact)
            if path.is_file() and path.stat().st_size == 0:
                empty.append(path)
        return tuple(empty)

    def validate_inputs(self, node: WorkflowNode) -> None:
        missing = self.missing_inputs(node)
        if missing:
            names = ", ".join(str(path) for path in missing)
            raise ArtifactError(f"Node '{node.id}' is missing input artifact(s): {names}.")

    def validate_outputs(self, node: WorkflowNode, *, reject_empty: bool = True) -> None:
        missing = self.missing_outputs(node)
        if missing:
            names = ", ".join(str(path) for path in missing)
            raise ArtifactError(f"Node '{node.id}' did not produce artifact(s): {names}.")
        if reject_empty:
            empty = self.empty_outputs(node)
            if empty:
                names = ", ".join(str(path) for path in empty)
                raise ArtifactError(f"Node '{node.id}' produced empty artifact(s): {names}.")


def producers(nodes: Iterable[WorkflowNode]) -> dict[str, str]:
    """Map each produced artifact to the node that produces it.

    Two nodes writing the same artifact is a race the orchestrator refuses to
    schedule, because with parallel waves the winner would be non-deterministic.
    """

    owners: dict[str, str] = {}
    for node in nodes:
        for artifact in node.produces:
            if artifact in owners and owners[artifact] != node.id:
                raise ArtifactError(f"Artifact '{artifact}' is produced by both '{owners[artifact]}' and '{node.id}'.")
            owners[artifact] = node.id
    return owners


def dataflow_issues(nodes: Iterable[WorkflowNode]) -> tuple[str, ...]:
    """Report consumed artifacts whose producer is not a declared dependency.

    This catches the classic mistake of wiring ``consumes``/``produces`` while
    forgetting ``depends_on``: the pipeline would appear to work when files are
    left over from an earlier run, then fail or use stale data in a clean
    workspace or a parallel run.
    """

    nodes = tuple(nodes)
    owners = producers(nodes)
    issues: list[str] = []
    for node in nodes:
        for artifact in node.consumes:
            owner = owners.get(artifact)
            if owner is None or owner == node.id:
                continue
            if owner not in node.depends_on:
                issues.append(f"Node '{node.id}' consumes '{artifact}' produced by '{owner}' but does not depend on it.")
    return tuple(issues)


def resolve_artifact_scope(nodes: Iterable[WorkflowNode], tracker: ArtifactTracker) -> Mapping[str, str]:
    """Expose every declared artifact as an absolute path for templating.

    Backends and input decks can then refer to ``{artifacts.<name>}`` without
    hard-coding layout, which keeps the project file portable across machines.
    """

    scope: dict[str, str] = {}
    for node in nodes:
        for artifact in (*node.produces, *node.consumes):
            scope.setdefault(artifact, str(tracker.path(artifact)))
            stem = Path(artifact).stem
            scope.setdefault(stem, str(tracker.path(artifact)))
    return scope
