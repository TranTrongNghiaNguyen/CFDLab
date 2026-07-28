"""
Provider factory.
"""

from __future__ import annotations

from .registry import ProviderRegistry


class ProviderFactory:

    @staticmethod
    def create() -> ProviderRegistry:

        return ProviderRegistry()