"""Results manager."""

from __future__ import annotations

from cfdlab.results.factory import ResultsFactory
from cfdlab.results.model import CFDResults
from cfdlab.results.repository import ResultsRepository


class ResultsManager:
    """Manager for CFD results."""

    def __init__(self) -> None:
        self._repository = ResultsRepository()

    def create_results(self, name: str) -> CFDResults:
        """Create CFD results."""

        results = ResultsFactory.create(name)

        self._repository.add(results)

        return results

    def get_results(self, results_id: str) -> CFDResults | None:
        """Get CFD results."""

        return self._repository.get(results_id)

    def list_results(self) -> list[CFDResults]:
        """List CFD results."""

        return self._repository.get_all()

    def delete_results(self, results_id: str) -> None:
        """Delete CFD results."""

        self._repository.remove(results_id)

    def clear_results(self) -> None:
        """Clear CFD results."""

        self._repository.clear()