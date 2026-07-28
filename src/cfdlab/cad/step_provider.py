from .provider import GeometryProvider

from pathlib import Path

class STEPProvider(GeometryProvider):

    def __init__(self, io, factory=None):
        self._io = io
        self._factory = factory



    def load(self, filename):
        shape = self._io.read(filename)

        if self._factory is None:
            return shape

        path = Path(filename)

        return self._factory.create(
            name=path.stem,
            geometry=shape,
            source=str(path),
        )