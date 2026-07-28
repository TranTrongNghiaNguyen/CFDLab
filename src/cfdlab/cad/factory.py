from OCP.TopoDS import TopoDS_Shape

from .model import GeometryModel


class GeometryFactory:

    def create(
        self,
        name="",
        geometry=None,
        source="",
        metadata=None,
    ):
        if metadata is None:
            metadata = {}

        # Backward compatibility:
        # factory.create(shape)
        if isinstance(name, TopoDS_Shape):
            geometry = name
            name = ""

        return GeometryModel(
            name=name,
            source=source,
            metadata=metadata,
            geometry=geometry,
        )