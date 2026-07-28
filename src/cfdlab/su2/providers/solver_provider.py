from __future__ import annotations

from typing import Any

from cfdlab.providers import Provider

from ..config import SU2Config
from ..solver import SU2Solver


class SU2SolverProvider(Provider):
    """Execute SU2 simulations."""

    def __init__(
        self,
        solver: SU2Solver,
        config_provider: SU2ConfigProvider,
    ):
        self._solver = solver
        self._config_provider = config_provider

    def solve(self, case: Any) -> None:

        config = self._get_config(case)

        self._solver.run(config.filename)

    @property
    def name(self) -> str:
        return "su2.solver"


    def available(self) -> bool:
        return True

    @staticmethod
    def _get_config(case: Any) -> SU2Config:

        if not hasattr(case, "config"):
            raise TypeError("Case must define a 'config' attribute.")

        config = case.config

        if not isinstance(config, SU2Config):
            raise TypeError(
                "case.config must be an SU2Config instance."
            )

        return config