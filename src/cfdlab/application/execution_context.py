"""Workflow execution context."""

from __future__ import annotations

from dataclasses import dataclass

from cfdlab.geometry.model import GeometryModel
from cfdlab.mesh.model import MeshModel
from cfdlab.project.model import CFDProject


@dataclass(slots=True)
class ExecutionContext:
    """
    Shared transient state exchanged between workflow steps.

    This context only contains objects produced and consumed during
    workflow execution. Long-lived engineering data remains managed
    by the corresponding domain aggregates and managers.
    """

    project: CFDProject

    geometry: GeometryModel | None = None

    mesh: MeshModel | None = None

    case_id: str | None = None