"""
Provider registry.
"""

from __future__ import annotations

from .base import Provider


class ProviderRegistry:

    def __init__(self):

        self._providers: dict[str, Provider] = {}

    def register(self, provider: Provider) -> None:

        self._providers[provider.name] = provider

    def unregister(self, name: str) -> None:

        self._providers.pop(name, None)

    def get(self, name: str) -> Provider:

        return self._providers[name]

    def exists(self, name: str) -> bool:

        return name in self._providers

    def names(self) -> list[str]:

        return sorted(self._providers.keys())

    def providers(self) -> list[Provider]:

        return list(self._providers.values())

    def providers_by_category(
        self,
        category: str,
    ) -> list[Provider]:

        return [
            provider
            for provider in self._providers.values()
            if provider.category == category
        ]

    def categories(self) -> list[str]:

        return sorted(
            {
                provider.category
                for provider in self._providers.values()
            }
        )

    def available_providers(
        self,
        category: str | None = None,
    ) -> list[Provider]:

        providers = self._providers.values()

        if category is not None:
            providers = (
                provider
                for provider in providers
                if provider.category == category
            )

        return [
            provider
            for provider in providers
            if provider.available()
        ]