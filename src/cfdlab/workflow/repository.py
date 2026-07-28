"""Workflow repository."""

from __future__ import annotations

from cfdlab.core.repository import BaseRepository
from cfdlab.workflow.model import CFDWorkflow


class WorkflowRepository(BaseRepository[CFDWorkflow]):
    """Repository for CFD workflows."""

    pass