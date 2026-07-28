from .repository import GeometryRepository


class GeometryDataset:
    """Coordinates loading geometry into a repository."""

    def __init__(self, provider):
        self._provider = provider
        self._repository = GeometryRepository()

    def repository(self) -> GeometryRepository:
        """Return the managed repository."""
        return self._repository
    
    def load(self):
        """Load models from the provider into the repository."""
        models = self._provider.load()

        self._repository.clear()

        for model in models:
            self._repository.add(model)

    def clear(self):
        """Remove all models from the repository."""
        self._repository.clear()

    def reload(self):
        """Reload models from the provider."""
        self.load()