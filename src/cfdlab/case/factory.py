"""Case factory."""

from cfdlab.case.model import CFDCase


class CaseFactory:
    """Factory for creating CFD cases."""

    @staticmethod
    def create(name: str) -> CFDCase:
        """Create a CFD case."""

        return CFDCase(name=name)