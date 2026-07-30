from __future__ import annotations

from .backend import GeometryBackend


class GeometryBackendRegistry:

    def __init__(self):
        self._registry = {}

    def register(
        self,
        name: str,
        backend: type[GeometryBackend],
    ):
        self._registry[name] = backend

    def create(self, name: str):
        return self._registry[name]()