"""CFD project model."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(slots=True)
class CFDProject:
    """CFDLab project aggregate root."""

    name: str

    id: str = field(default_factory=lambda: str(uuid4()))

    geometry_id: str | None = None
    mesh_id: str | None = None
    physics_id: str | None = None
    solver_id: str | None = None
    results_id: str | None = None

    backend: str = "su2"

    material_ids: list[str] = field(default_factory=list)
    boundary_ids: list[str] = field(default_factory=list)
    field_ids: list[str] = field(default_factory=list)
    case_ids: list[str] = field(default_factory=list)

    workflow_id: str | None = None

    # ------------------------------------------------------------------
    # New aggregate API
    # ------------------------------------------------------------------

    def assign_geometry(self, geometry_id: str) -> None:
        self.geometry_id = geometry_id

    def assign_mesh(self, mesh_id: str) -> None:

        if self.geometry_id is None:
            raise ValueError(
                "Cannot assign a mesh before assigning geometry."
            )

        self.mesh_id = mesh_id

    def assign_physics(self, physics_id: str) -> None:

        if self.mesh_id is None:
            raise ValueError(
                "Cannot assign physics before assigning a mesh."
            )

        self.physics_id = physics_id

    def assign_solver(self, solver_id: str) -> None:

        if self.physics_id is None:
            raise ValueError(
                "Cannot assign a solver before assigning physics."
            )

        self.solver_id = solver_id

    def assign_results(self, results_id: str) -> None:
        self.results_id = results_id

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------

    def set_workflow(self, workflow_id: str) -> None:
        self.workflow_id = workflow_id

    def set_backend(self, backend: str) -> None:
        self.backend = backend

    # ------------------------------------------------------------------
    # Orchestration API
    # ------------------------------------------------------------------

    def import_geometry(self, geometry_id: str) -> None:
        """Import/attach a geometry to this project."""

        self.assign_geometry(geometry_id)

    def generate_mesh(self, mesh_id: str) -> None:
        """Attach a generated mesh to this project."""

        self.assign_mesh(mesh_id)

    def configure_physics(self, physics_id: str) -> None:
        """Attach a physics configuration to this project."""

        self.assign_physics(physics_id)

    def configure_solver(self, solver_id: str) -> None:
        """Attach a solver configuration to this project."""

        self.assign_solver(solver_id)

    def collect_results(self, results_id: str) -> None:
        """Attach simulation results to this project."""

        self.assign_results(results_id)

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------

    def add_material(self, material_id: str) -> None:

        if material_id not in self.material_ids:
            self.material_ids.append(material_id)

    def remove_material(self, material_id: str) -> None:

        if material_id in self.material_ids:
            self.material_ids.remove(material_id)

    def add_boundary(self, boundary_id: str) -> None:

        if boundary_id not in self.boundary_ids:
            self.boundary_ids.append(boundary_id)

    def remove_boundary(self, boundary_id: str) -> None:

        if boundary_id in self.boundary_ids:
            self.boundary_ids.remove(boundary_id)

    def add_field(self, field_id: str) -> None:

        if field_id not in self.field_ids:
            self.field_ids.append(field_id)

    def remove_field(self, field_id: str) -> None:

        if field_id in self.field_ids:
            self.field_ids.remove(field_id)

    def add_case(self, case_id: str) -> None:

        if case_id not in self.case_ids:
            self.case_ids.append(case_id)

    def remove_case(self, case_id: str) -> None:

        if case_id in self.case_ids:
            self.case_ids.remove(case_id)

    # ------------------------------------------------------------------
    # Legacy compatibility API
    # TODO: Remove after all callers migrate to assign_*().
    # ------------------------------------------------------------------

    def set_geometry(self, geometry_id: str) -> None:
        self.geometry_id = geometry_id

    def set_mesh(self, mesh_id: str) -> None:
        self.mesh_id = mesh_id

    def set_physics(self, physics_id: str) -> None:
        self.physics_id = physics_id

    def set_solver(self, solver_id: str) -> None:
        self.solver_id = solver_id

    def set_results(self, results_id: str) -> None:
        self.results_id = results_id