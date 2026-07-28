"""Geometry repository."""

from __future__ import annotations

from cfdlab.geometry.model import GeometryModel


class GeometryRepository:

    def __init__(self):
        self._geometries: dict[str, GeometryModel] = {}

    def add(self, geometry: GeometryModel) -> None:
        self._geometries[geometry.name] = geometry

    def get(self, name: str) -> GeometryModel:
        return self._geometries[name]

    def exists(self, name: str) -> bool:
        return name in self._geometries

    def count(self) -> int:
        return len(self._geometries)

    def remove(self, name: str) -> None:
        del self._geometries[name]


    def list(self) -> list[GeometryModel]:
        return list(self._geometries.values())


    def clear(self) -> None:
        self._geometries.clear()