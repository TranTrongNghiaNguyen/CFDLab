"""Results repository."""

from __future__ import annotations

from cfdlab.core.repository import BaseRepository
from cfdlab.results.model import CFDResults


class ResultsRepository(BaseRepository[CFDResults]):
    """Repository for CFD results."""

    pass