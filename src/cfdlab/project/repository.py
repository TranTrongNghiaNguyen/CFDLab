"""Project repository."""

from __future__ import annotations

from cfdlab.core.repository import BaseRepository
from cfdlab.project.model import CFDProject


class ProjectRepository(BaseRepository[CFDProject]):
    """Repository for CFD projects."""

    pass