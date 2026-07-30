"""Persistent run state and provenance for hot-reloading CAE workflow graphs.

The state store answers one question for every node: *given the current
parameters, command, and input files, has this exact work already been done
successfully?* If yes, the external program is not launched again. That is what
makes an incremental re-run cheap after a single parameter edit.

It also records provenance so a result can be traced back: which command ran,
when, how long it took, which input digests it saw, and which output digests it
produced. Provenance is what makes a study reproducible months later.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
from typing import Any

from .artifacts import ArtifactTracker
from .backend import BackendConfigurationError, BackendResult, CommandBackend
from .graph import WorkflowNode

STATE_VERSION = 2


class StateError(RuntimeError):
    """Raised when orchestration state cannot be read or written."""


@dataclass(frozen=True, slots=True)
class NodeRecord:
    """The persisted outcome of one node execution."""

    node_id: str
    signature: str
    status: str
    started_at: str | None = None
    finished_at: str | None = None
    duration_seconds: float | None = None
    returncode: int | None = None
    command: tuple[str, ...] = ()
    inputs: Mapping[str, Any] | None = None
    outputs: Mapping[str, Any] | None = None
    attempts: int = 1

    @property
    def succeeded(self) -> bool:
        return self.status == "succeeded"

    def as_document(self) -> dict[str, Any]:
        return {
            "signature": self.signature,
            "status": self.status,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "duration_seconds": self.duration_seconds,
            "returncode": self.returncode,
            "command": list(self.command),
            "inputs": dict(self.inputs or {}),
            "outputs": dict(self.outputs or {}),
            "attempts": self.attempts,
        }

    @classmethod
    def from_document(cls, node_id: str, document: Mapping[str, Any]) -> "NodeRecord":
        return cls(
            node_id=node_id,
            signature=str(document.get("signature", "")),
            status=str(document.get("status", "unknown")),
            started_at=document.get("started_at"),
            finished_at=document.get("finished_at"),
            duration_seconds=document.get("duration_seconds"),
            returncode=document.get("returncode"),
            command=tuple(document.get("command", ())),
            inputs=document.get("inputs") or {},
            outputs=document.get("outputs") or {},
            attempts=int(document.get("attempts", 1) or 1),
        )


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _file_digest(path: str | Path) -> str | None:
    """Content digest of a template file, or None when it is missing."""

    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None



class StateStore:
    """Stores node signatures and provenance so unchanged work can be skipped."""

    def __init__(self, path: str | Path, tracker: ArtifactTracker | None = None) -> None:
        self.path = Path(path)
        self.tracker = tracker
        # The state file conventionally lives in ``<project root>/.cfdlab/``, so
        # relative artifact names stay resolvable even when a caller does not
        # pass a root. Falling back to the process working directory would
        # silently fingerprint files from the wrong place.
        self.root = self.path.parent.parent if self.path.parent.name == ".cfdlab" else self.path.parent
        self._document: dict[str, Any] = {"version": STATE_VERSION, "nodes": {}, "runs": []}
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as error:
                raise StateError(f"Cannot load state file {self.path}: {error}") from error
            if isinstance(loaded, dict):
                self._document = loaded
            self._document.setdefault("nodes", {})
            self._document.setdefault("runs", [])
            # A state file written by an older layout is kept but treated as
            # unusable for skip decisions, because its signatures were computed
            # with a different input fingerprint.
            if int(self._document.get("version", 1)) != STATE_VERSION:
                self._document["nodes"] = {}
                self._document["version"] = STATE_VERSION

    # ------------------------------------------------------------------ signature

    def _artifact_records(self, artifacts: tuple[str, ...], root: str | Path | None = None) -> dict[str, Any]:
        tracker = self.tracker or ArtifactTracker(root if root is not None else self.root)
        return tracker.fingerprint(artifacts)

    def compute_signature(self, node: WorkflowNode, backend: CommandBackend, parameters: Mapping[str, Any], root: str | Path) -> str:
        """Hash everything that would change the meaning of this node's work.

        The digest covers the node contract, the backend definition, the rendered
        command, the parameters, and the *content* of every consumed artifact. A
        touched-but-unchanged input therefore does not force a re-run, while an
        edited input always does.
        """

        payload: dict[str, Any] = {
            "node": {
                "id": node.id,
                "stage": node.stage.value,
                "backend": node.backend,
                "depends_on": list(node.depends_on),
                "consumes": list(node.consumes),
                "produces": list(node.produces),
                "watches": list(node.watches),
            },
            "backend": {
                "name": backend.name,
                "command": list(backend.command),
                "cwd": str(backend.cwd) if backend.cwd is not None else None,
                "environment": dict(backend.environment or {}),
            },
            "parameters": parameters,
        }
        try:
            payload["rendered_command"] = list(backend.render_command(parameters))
        except BackendConfigurationError:
            payload["render_error"] = True
        # An input deck is as much a part of this node's meaning as its command:
        # editing a turbulence model inside a solver template changes the physics
        # while the command line stays identical. The key is only added when decks
        # exist so signatures of deck-free projects stay byte-for-byte compatible.
        if backend.decks:
            payload["decks"] = [
                {
                    "template": str(deck.template),
                    "output": str(deck.output),
                    "digest": _file_digest(deck.template),
                }
                for deck in backend.decks
            ]

        records = self._artifact_records(node.consumes, root)
        payload["inputs"] = {name: None if record is None else record.get("digest") for name, record in records.items()}
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    # --------------------------------------------------------------------- lookup

    def record(self, node_id: str) -> NodeRecord | None:
        nodes = self._document.get("nodes", {})
        if not isinstance(nodes, dict):
            return None
        document = nodes.get(node_id)
        return NodeRecord.from_document(node_id, document) if isinstance(document, dict) else None

    def records(self) -> tuple[NodeRecord, ...]:
        nodes = self._document.get("nodes", {})
        if not isinstance(nodes, dict):
            return ()
        return tuple(NodeRecord.from_document(node_id, document) for node_id, document in sorted(nodes.items()) if isinstance(document, dict))

    def is_current(self, node: WorkflowNode, signature: str, root: str | Path | None = None) -> bool:
        """True when the recorded success still matches signature *and* outputs.

        Checking the recorded output digests closes the hole where a produced
        file was deleted or edited by hand after a successful run: the node must
        then run again even though its inputs did not change.
        """

        record = self.record(node.id)
        if record is None or not record.succeeded or record.signature != signature:
            return False
        if not node.produces:
            return True
        expected = record.outputs or {}
        current = self._artifact_records(node.produces, root)
        for name, current_record in current.items():
            previous = expected.get(name)
            if current_record is None:
                return False
            if isinstance(previous, Mapping) and previous.get("digest") not in (None, current_record.get("digest")):
                return False
            if previous is None:
                return False
        return True

    def stale_nodes(self, nodes: tuple[WorkflowNode, ...]) -> tuple[str, ...]:
        """Nodes with no successful record, i.e. what a resume must still run."""

        return tuple(node.id for node in nodes if (record := self.record(node.id)) is None or not record.succeeded)

    # -------------------------------------------------------------------- mutation

    def mark_running(self, node: WorkflowNode, signature: str) -> None:
        nodes = self._document.setdefault("nodes", {})
        previous = self.record(node.id)
        nodes[node.id] = NodeRecord(node.id, signature, "running", started_at=_now(), attempts=(previous.attempts + 1) if previous else 1).as_document()

    def mark_succeeded(self, node: WorkflowNode, signature: str, result: BackendResult | None = None, root: str | Path | None = None) -> None:
        self._finish(node, signature, "succeeded", result, root)

    def mark_failed(self, node: WorkflowNode, signature: str, result: BackendResult | None = None, root: str | Path | None = None) -> None:
        self._finish(node, signature, "failed", result, root)

    def _finish(self, node: WorkflowNode, signature: str, status: str, result: BackendResult | None, root: str | Path | None) -> None:
        nodes = self._document.setdefault("nodes", {})
        previous = self.record(node.id)
        base = Path(root) if root is not None else self.root
        nodes[node.id] = NodeRecord(
            node_id=node.id,
            signature=signature,
            status=status,
            started_at=previous.started_at if previous is not None else None,
            finished_at=_now(),
            duration_seconds=None if result is None else result.duration_seconds,
            returncode=None if result is None else result.returncode,
            command=() if result is None else tuple(result.command),
            inputs=self._artifact_records(node.consumes, base),
            outputs=self._artifact_records(node.produces, base),
            attempts=previous.attempts if previous is not None and previous.status == "running" else ((previous.attempts + 1) if previous is not None else 1),
        ).as_document()

    def invalidate(self, node_ids: set[str] | tuple[str, ...] | list[str]) -> None:
        nodes = self._document.setdefault("nodes", {})
        for node_id in node_ids:
            nodes.pop(node_id, None)

    def append_run(self, summary: Mapping[str, Any]) -> None:
        """Append one run summary to the audit trail (most recent last)."""

        runs = self._document.setdefault("runs", [])
        if isinstance(runs, list):
            runs.append({"at": _now(), **dict(summary)})
            del runs[:-50]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._document["version"] = STATE_VERSION
        self.path.write_text(json.dumps(self._document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
