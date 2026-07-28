import pytest

from cfdlab.mesh import MeshGenerator
from cfdlab.mesh import MeshModel
from cfdlab.mesh import MeshProvider


class DummyProvider(MeshProvider):

    @property
    def name(self) -> str:
        return "dummy"

    def available(self) -> bool:
        return True

    def generate_from_geometry(
        self,
        geometry,
        *,
        options=None,
    ) -> MeshModel:
        return MeshModel(name="dummy")

    def test_custom_provider():

        provider = DummyProvider()

        generator = MeshGenerator(provider)

        assert generator.provider is provider