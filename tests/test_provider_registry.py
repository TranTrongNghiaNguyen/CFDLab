from cfdlab.providers import Provider
from cfdlab.providers import ProviderRegistry


class DummyProvider(Provider):

    @property
    def name(self):

        return "dummy"

    def available(self):

        return True


def test_register_provider():

    registry = ProviderRegistry()

    registry.register(DummyProvider())

    assert registry.exists("dummy")

    assert registry.get("dummy").available()


def test_unregister_provider():

    registry = ProviderRegistry()

    registry.register(DummyProvider())

    registry.unregister("dummy")

    assert not registry.exists("dummy")


class GeometryProvider(Provider):

    @property
    def name(self):
        return "geometry"

    @property
    def category(self):
        return "geometry"

    def available(self):
        return True


class SolverProvider(Provider):

    @property
    def name(self):
        return "solver"

    @property
    def category(self):
        return "solver"

    def available(self):
        return True


    def test_categories():

        registry = ProviderRegistry()

        registry.register(GeometryProvider())
        registry.register(SolverProvider())

        assert registry.categories() == [
            "geometry",
            "solver",
        ]


    def test_providers_by_category():

        registry = ProviderRegistry()

        geometry = GeometryProvider()

        registry.register(geometry)
        registry.register(SolverProvider())

        providers = registry.providers_by_category("geometry")

        assert providers == [geometry]


    def test_available_providers():

        registry = ProviderRegistry()

        registry.register(GeometryProvider())
        registry.register(SolverProvider())

        providers = registry.available_providers()

        assert len(providers) == 2


    def test_available_geometry_providers():

        registry = ProviderRegistry()

        geometry = GeometryProvider()

        registry.register(geometry)
        registry.register(SolverProvider())

        providers = registry.available_providers("geometry")

        assert providers == [geometry]