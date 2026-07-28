"""
High-level airfoil dataset manager.
"""

from __future__ import annotations

from .repository import AirfoilRepository

from .search import AirfoilSearch

from .multiprovider import MultiProvider

class AirfoilDataset:
    """
    High-level interface to an airfoil repository.
    """

    def __init__(
        self,
    ):
        self.repository = AirfoilRepository()

        self.search_engine = AirfoilSearch(
            self.repository.database,
        )

        self.providers = MultiProvider()
        
    def load_file(
        self,
        filename,
        overwrite: bool = False,
    ):
        """
        Load one airfoil file.
        """

        self.repository.load_file(
            filename,
            overwrite=overwrite,
        )


    def load_directory(
        self,
        directory,
        overwrite: bool = False,
    ) -> int:
        """
        Load a directory.
        """

        return self.repository.load_directory(
            directory,
            overwrite=overwrite,
        )


    def count(
        self,
    ) -> int:
        """
        Number of records.
        """

        return self.repository.count()


    def clear(
        self,
    ):
        """
        Clear dataset.
        """

        self.repository.clear()

    def get(
        self,
        name,
    ):
        """
        Get one record.
        """

        return self.repository.get(
            name,
        )


    def exists(
        self,
        name,
    ) -> bool:
        """
        Check existence.
        """

        return self.repository.exists(
            name,
        )


    def list(
        self,
    ):
        """
        List names.
        """

        return self.repository.list()
    
    def search(
        self,
        keyword,
    ):
        """
        Search airfoils.
        """

        return self.search_engine.search(
            keyword,
        )
    
    def add_provider(
        self,
        provider,
    ):
        """
        Add a provider to the dataset.
        """

        self.providers.add_provider(
            provider,
        )

    def remove_provider(
        self,
        provider,
    ):
        """
        Remove a provider from the dataset.
        """

        self.providers.remove_provider(
            provider,
        )

    def list_providers(
        self,
    ):
        """
        Return all registered providers.
        """

        return self.providers.list_providers()
    
    def primary_provider(
        self,
    ):
        """
        Return the primary provider.
        """

        return self.providers.primary_provider()
    
    def lookup_provider(
        self,
        airfoil: str,
    ):
        """
        Return the provider containing the airfoil.
        """

        return self.providers.lookup_provider(
            airfoil,
        )