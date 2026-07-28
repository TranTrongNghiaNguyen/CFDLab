"""
Mirror manager for airfoil providers.
"""

from .multiprovider import MultiProvider


from .cache import CacheManager
from .download import DownloadManager


class MirrorManager:

    def __init__(
        self,
        downloader: DownloadManager | None = None,
        cache: CacheManager | None = None,
    ):
        self.providers = MultiProvider()

        self._priorities = {}

        self.downloader = (
            downloader
            if downloader is not None
            else DownloadManager()
        )

        self.cache = (
            cache
            if cache is not None
            else CacheManager()
        )

    def add_provider(
        self,
        provider,
        priority: int = 0,
    ):
        """
        Register a provider.
        """

        self.providers.add_provider(
            provider,
        )

        self._priorities[
            provider
        ] = priority

    def remove_provider(
        self,
        provider,
    ):
        """
        Remove a provider.
        """
        self.providers.remove_provider(
            provider,
        )

    def list_providers(
        self,
    ):
        """
        Return providers ordered by priority.
        """

        providers = list(
            self.providers.list_providers()
        )

        providers.sort(
            key=lambda provider: self._priorities.get(
                provider,
                0,
            ),
            reverse=True,
        )

        return tuple(
            providers,
        )
    
    def exists(
        self,
        name: str,
    ) -> bool:
        """
        Return True if any provider contains the airfoil.
        """

        for provider in self.list_providers():
            if provider.exists(name):
                return True

        return False


    def load_record(
        self,
        name: str,
    ):
        """
        Load the first matching airfoil record.
        """

        for provider in self.list_providers():
            if provider.exists(name):
                return provider.load_record(
                    name,
                )

        return None
    
    def resolve(
        self,
        name: str,
    ):
        """
        Resolve an airfoil record.
        """

        record = self.load_record(
            name,
        )

        if record is not None:
            return record

        path = self.downloader.resolve(
            name,
        )

        if path is None:
            return None

        self.cache.register_file(
            path,
        )

        return self.cache.load_record(
            path,
        )