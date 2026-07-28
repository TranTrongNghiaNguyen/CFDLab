from __future__ import annotations

from cfdlab.providers import Provider


class SU2GeometryProvider(Provider):
    """Geometry provider for the SU2 backend."""

    def prepare(self, case):
        """
        Prepare geometry for the backend.

        For now, SU2 consumes an existing mesh/geometry,
        so there is no backend-specific work to perform.
        """
        return None

    @property
    def name(self) -> str:
        return "su2.geometry"


    def available(self) -> bool:
        return True