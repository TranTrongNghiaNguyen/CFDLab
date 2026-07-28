from cfdlab.mesh.gmsh_provider import GmshProvider


class FakeGeometryBackend:

    def translate(self, geometry):
        self.called = True


class FakeMesher:

    def generate(
        self,
        dimension,
        options=None,
    ):
        self.called = True
        return "mesh"


def test_provider_uses_injected_dependencies():

    geometry_backend = FakeGeometryBackend()

    mesher = FakeMesher()

    provider = GmshProvider(
        geometry_backend=geometry_backend,
        mesher=mesher,
    )

    assert provider._geometry_backend is geometry_backend

    assert provider._mesher is mesher