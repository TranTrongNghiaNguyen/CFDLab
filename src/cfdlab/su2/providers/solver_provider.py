# src/cfdlab/su2/providers/solver_provider.py

from __future__ import annotations

from pathlib import Path
from typing import Any

from cfdlab.providers import Provider

from ..config import SU2Config
from ..solver import SU2Solver
from .config_provider import SU2ConfigProvider


class SU2SolverProvider(Provider):
    """Execute SU2 simulations."""

    def __init__(
        self,
        solver: SU2Solver,
        config_provider: SU2ConfigProvider,
    ) -> None:
        self._solver = solver
        self._config_provider = config_provider

    @property
    def name(self) -> str:
        return "su2.solver"

    def available(self) -> bool:
        return True

    def solve(
        self,
        case: Any,
    ) -> None:
        """
        Execute an SU2 simulation.

        Preconditions
        -------------
        * case.config exists.
        * case.config is an SU2Config.
        * config.filename is set.
        * configuration file exists on disk.
        """

        config = self._config_provider.get(case)

        filename = getattr(config, "filename", None)

        if not filename:
            raise ValueError(
                "SU2 configuration filename is not set. "
                "Generate the configuration first."
            )

        config_path = Path(filename)

        if not config_path.exists():
            raise FileNotFoundError(
                f"SU2 configuration file does not exist: "
                f"{config_path}\n"
                "Call SU2Config.write() or "
                "backend.write_case(case) first."
            )

        self._solver.run(config_path)