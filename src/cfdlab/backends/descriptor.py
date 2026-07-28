# src/cfdlab/backends/descriptor.py

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class BackendDescriptor:
    """Describe the capabilities provided by a backend."""

    name: str

    geometry: object | None = None
    mesh: object | None = None
    config: object | None = None
    solver: object | None = None
    results: object | None = None

    @property
    def has_geometry(self) -> bool:
        return self.geometry is not None

    @property
    def has_mesh(self) -> bool:
        return self.mesh is not None

    @property
    def has_config(self) -> bool:
        return self.config is not None

    @property
    def has_solver(self) -> bool:
        return self.solver is not None

    @property
    def has_results(self) -> bool:
        return self.results is not None