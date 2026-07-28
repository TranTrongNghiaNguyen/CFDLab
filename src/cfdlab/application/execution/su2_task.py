# src/cfdlab/application/execution/su2_task.py

from __future__ import annotations

from pathlib import Path

from .subprocess_task import SubprocessTask


class SU2Task(SubprocessTask):
    """
    Execution task for running SU2_CFD.
    """

    def __init__(
        self,
        configuration: Path,
    ) -> None:
        self._configuration = configuration

        super().__init__(
            [
                "SU2_CFD",
                str(configuration),
            ]
        )

    @property
    def configuration(self) -> Path:
        return self._configuration

    def validate(self) -> None:
        super().validate()

        if not self._configuration.exists():
            raise FileNotFoundError(
                self._configuration
            )