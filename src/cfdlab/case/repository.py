"""Case repository."""

from __future__ import annotations

from cfdlab.core.repository import BaseRepository
from cfdlab.case.model import CFDCase


class CaseRepository(BaseRepository[CFDCase]):
    """Repository for CFD cases."""

    pass