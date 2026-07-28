"""Project manager."""

from __future__ import annotations

from cfdlab.project.factory import ProjectFactory
from cfdlab.project.model import CFDProject
from cfdlab.project.repository import ProjectRepository


class ProjectManager:
    """Manager for CFD projects."""

    def __init__(
        self,
        repository: ProjectRepository | None = None,
    ) -> None:
        self._repository = repository or ProjectRepository()

    def create_project(self, name: str) -> CFDProject:
        project = ProjectFactory.create(name)

        return self._add(project)

    def get_project(self, project_id: str) -> CFDProject | None:
        return self._repository.get(project_id)

    def list_projects(self) -> list[CFDProject]:
        return self._repository.get_all()

    def delete_project(self, project_id: str) -> None:
        self._repository.remove(project_id)

    def clear_projects(self) -> None:
        self._repository.clear()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _add(
        self,
        project: CFDProject,
    ) -> CFDProject:
        self._repository.add(project)
        return project