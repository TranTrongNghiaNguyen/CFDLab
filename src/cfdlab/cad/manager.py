from .dataset import GeometryDataset


class GeometryManager:
    """Facade for geometry management."""

    def __init__(self, provider):
        self._dataset = GeometryDataset(provider)
        self._provider = provider

    def load(self):
        self._dataset.load()

    def import_file(self, filename):
        model = self._provider.load(filename)

        self._dataset.repository().add(model)

        return model

    def count(self):
        return self._dataset.repository().count()

    def get(self, name):
        return self._dataset.repository().get(name)

    def exists(self, name):
        return self._dataset.repository().exists(name)

    def list(self):
        return self._dataset.repository().list() 
    
    def remove(self, name):
        self._dataset.repository().remove(name)
        
    def clear(self):
        self._dataset.clear()