"""Results factory."""

from __future__ import annotations

from cfdlab.results.model import CFDResults


class ResultsFactory:
    """Factory for CFD results."""

    @staticmethod
    def create(name: str) -> CFDResults:
        """Create CFD results."""

        return CFDResults(name=name)