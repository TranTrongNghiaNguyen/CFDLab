"""Case manager."""

from __future__ import annotations

from cfdlab.case.factory import CaseFactory
from cfdlab.case.model import CFDCase
from cfdlab.case.repository import CaseRepository


class CaseManager:
    """Manager for CFD cases."""

    def __init__(self) -> None:
        self._repository = CaseRepository()

    def create_case(self, name: str) -> CFDCase:
        """Create a CFD case."""

        case = CaseFactory.create(name)

        self._repository.add(case)

        return case

    def get_case(self, case_id: str) -> CFDCase | None:
        """Get a CFD case."""

        return self._repository.get(case_id)

    def list_cases(self) -> list[CFDCase]:
        """List all CFD cases."""

        return self._repository.get_all()

    def delete_case(self, case_id: str) -> None:
        """Delete a CFD case."""

        self._repository.remove(case_id)

    def clear_cases(self) -> None:
        """Clear all CFD cases."""

        self._repository.clear()

    def assign_geometry(
        self,
        case_id: str,
        geometry_id: str,
    ) -> None:
        """Assign a geometry to a CFD case."""

        case = self.get_case(case_id)

        if case is None:
            raise ValueError(f"Case '{case_id}' not found.")

        case.geometry_id = geometry_id