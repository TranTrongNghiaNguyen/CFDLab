class GeometryIO:
    """Base class for geometry file I/O."""

    def read(self, filename):
        raise NotImplementedError

    def write(self, filename, geometry):
        raise NotImplementedError