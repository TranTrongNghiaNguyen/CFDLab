from __future__ import annotations

from pathlib import Path
from typing import Any

from cfdlab.providers import Provider

from ..results import SU2Results


class SU2ResultsProvider(Provider):
    """Load SU2 simulation results."""

    def __init__(self):

        self._cache: dict[Path, SU2Results] = {}

    def read(self, case: Any) -> SU2Results:

        if hasattr(case, "case_directory"):
            directory = Path(case.case_directory)
        else:
            directory = case.config.filename.parent

        if directory in self._cache:
            return self._cache[directory]

        results = SU2Results(directory)
        results.read()

        self._cache[directory] = results

        return results

    def refresh(self, case: Any) -> SU2Results:

        if hasattr(case, "case_directory"):
            directory = Path(case.case_directory)
        else:
            directory = case.config.filename.parent

        self._cache.pop(directory, None)

        return self.read(case)

    def clear_cache(self) -> None:

        self._cache.clear()

    @property
    def name(self) -> str:
        return "su2.results"

    def available(self) -> bool:
        return True