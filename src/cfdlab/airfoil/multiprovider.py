"""
Multi-provider orchestration.
"""

from pathlib import Path

from cfdlab.airfoil.cache import CacheManager
from cfdlab.airfoil.download import DownloadManager
from cfdlab.airfoil.providers.provider import DatasetProvider


class MultiProvider:
    """
    Coordinate multiple dataset providers.
    """

    def __init__(
        self,
        *,
        cache: CacheManager | None = None,
        downloader: DownloadManager | None = None,
    ):
        self.cache = (
            cache
            if cache is not None
            else CacheManager()
        )

        self.downloader = (
            downloader
            if downloader is not None
            else DownloadManager()
        )

        self.providers = []

    def add_provider(
        self,
        provider: DatasetProvider,
    ) -> None:
        """
        Register a dataset provider.
        """
        self.providers.append(
            provider,
        )

    def remove_provider(
        self,
        provider,
    ) -> None:
        """
        Remove a dataset provider.
        """
        self.providers.remove(
            provider,
        )

    def list_providers(
        self,
    ) -> tuple:
        """
        Return registered providers.
        """
        return tuple(
            self.providers,
        )
    
    def get_provider(
        self,
        name: str,
    ):
        """
        Return a provider by name.
        """
        for provider in self.providers:
            if provider.name == name:
                return provider

        return None
    
    def primary_provider(
        self,
    ):
        """
        Return the highest-priority provider.
        """
        if not self.providers:
            return None

        return self.providers[0]
    
    def lookup_provider(
        self,
        airfoil: str,
):
        """
        Return the first provider containing the airfoil.
        """
        for provider in self.list_providers():
            if provider.exists(airfoil):
                return provider

        return None
    
    def load_record(
        self,
        airfoil: str,
    ):
        """
        Load an airfoil record from the first matching provider.
        """
        provider = self.lookup_provider(
            airfoil,
        )

        if provider is None:
            return None

        return provider.load_record(
            airfoil,
        )
    
    def get_path(
        self,
        airfoil: str,
    ) -> Path | None:
        """
        Return the path of the first matching airfoil.
        """
        provider = self.lookup_provider(
            airfoil,
        )

        if provider is None:
            return None

        return provider.get(
            airfoil,
        )