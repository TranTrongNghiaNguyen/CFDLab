# src/cfdlab/su2/providers/config_provider.py

from __future__ import annotations

from typing import Any

from cfdlab.providers import Provider

from ..config import SU2Config


class SU2ConfigProvider(Provider):
    """Access and persist SU2 configuration."""

    @property
    def name(self) -> str:
        return "su2.config"

    def available(self) -> bool:
        return True

    def get(
        self,
        case: Any,
    ) -> SU2Config:
        """
        Return the SU2 configuration associated with a case.
        """

        if not hasattr(case, "config"):
            raise TypeError(
                "Case must define a 'config' attribute."
            )

        config = case.config

        if not isinstance(config, SU2Config):
            raise TypeError(
                "case.config must be an SU2Config instance."
            )

        return config

    def write(
        self,
        case: Any,
    ) -> None:
        """
        Write the SU2 configuration to disk.
        """

        self.get(case).write()