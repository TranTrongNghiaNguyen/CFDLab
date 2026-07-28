# src/cfdlab/application/execution/tasks/import_geometry_task.py

from __future__ import annotations

from dataclasses import dataclass

from cfdlab.application.execution import ExecutionTask


@dataclass(slots=True, frozen=True)
class ImportGeometryTask(ExecutionTask):
    """
    Import a geometry file into the project.
    """

    filename: str

    @property
    def name(self) -> str:
        return "import_geometry"

    def validate(self) -> None:
        if not self.filename:
            raise ValueError("Geometry filename is required.")