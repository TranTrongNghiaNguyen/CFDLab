"""Geometry manager."""

from __future__ import annotations

from cfdlab.geometry.model import GeometryModel
from cfdlab.geometry.repository import GeometryRepository


class GeometryManager:

    def __init__(
        self,
        repository: GeometryRepository,
    ):
        self._repository = repository

    def add(
        self,
        geometry: GeometryModel,
    ) -> None:
        self._repository.add(geometry)

    def get(
        self,
        name: str,
    ) -> GeometryModel:
        return self._repository.get(name)

    def exists(
        self,
        name: str,
    ) -> bool:
        return self._repository.exists(name)

    def count(self) -> int:
        return self._repository.count()

    def remove(self, name: str) -> None:
        self._repository.remove(name)


    def list(self) -> list[GeometryModel]:
        return self._repository.list()


    def clear(self) -> None:
        self._repository.clear()