from cfdlab.mesh.model import MeshModel


class MeshFactory:

    def create(
        self,
        name="",
        nodes=None,
        elements=None,
        metadata=None,
    ):
        if metadata is None:
            metadata = {}

        return MeshModel(
            name=name,
            nodes=nodes,
            elements=elements,
            metadata=metadata,
        )