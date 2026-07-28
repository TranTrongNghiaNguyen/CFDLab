# src/cfdlab/application/execution/context.py

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class ExecutionContext:
    """
    Runtime state shared during execution.

    This object is transient and must never contain
    domain entities.
    """

    working_directory: Path | None = None

    environment: dict[str, str] = field(default_factory=dict)

    variables: dict[str, Any] = field(default_factory=dict)