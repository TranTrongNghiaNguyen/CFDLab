"""Material repository."""

from __future__ import annotations

from cfdlab.core.repository import BaseRepository
from cfdlab.material.model import MaterialModel


class MaterialRepository(BaseRepository[MaterialModel]):
    """Material repository."""

    pass