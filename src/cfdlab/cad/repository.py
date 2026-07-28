from .model import GeometryModel


class GeometryRepository:
    """Repository for managing GeometryModel instances."""

    def __init__(self):
        self._models: dict[str, GeometryModel] = {}

    def add(self, model: GeometryModel) -> None:
        self._models[model.name] = model

    def get(self, name: str) -> GeometryModel | None:
        return self._models.get(name)

    def remove(self, name: str) -> None:
        self._models.pop(name, None)

    def exists(self, name: str) -> bool:
        return name in self._models

    def clear(self) -> None:
        self._models.clear()

    def count(self) -> int:
        return len(self._models)

    def list(self) -> list[str]:
        return list(self._models.keys())