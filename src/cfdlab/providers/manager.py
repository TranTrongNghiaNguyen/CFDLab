"""
Provider manager.
"""

from __future__ import annotations

from .registry import ProviderRegistry
from .base import Provider


class ProviderManager:

    def __init__(
        self,
        registry: ProviderRegistry,
    ):

        self._registry = registry

    def get(
        self,
        name: str,
    ) -> Provider:

        return self._registry.get(name)

    def available(
        self,
        name: str,
    ) -> bool:

        return self.get(name).available()

    def providers(
        self,
        category: str,
    ) -> list[Provider]:

        return self._registry.providers_by_category(category)

    def categories(self) -> list[str]:

        return self._registry.categories()

    def available_providers(
        self,
        category: str | None = None,
    ):

        return self._registry.available_providers(category)