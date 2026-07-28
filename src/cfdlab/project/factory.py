"""Project factory."""

from __future__ import annotations

from cfdlab.project.model import CFDProject


class ProjectFactory:
    """
    Factory responsible for creating new CFDProject aggregates.

    Additional initialization logic should be implemented here
    instead of spreading it across the application.
    """

    @staticmethod
    def create(name: str) -> CFDProject:
        return CFDProject(name=name)