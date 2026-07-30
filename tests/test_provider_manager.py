from cfdlab.providers import Provider
from cfdlab.providers import ProviderManager
from cfdlab.providers import ProviderRegistry


class DummyProvider(Provider):

    @property
    def name(self):

        return "dummy"

    def available(self):

        return True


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


def test_provider_manager():

    registry = ProviderRegistry()

    registry.register(DummyProvider())

    manager = ProviderManager(registry)

    assert manager.available("dummy")


def test_provider_categories():

    registry = ProviderRegistry()

    registry.register(GeometryProvider())
    registry.register(SolverProvider())

    manager = ProviderManager(registry)

    assert manager.categories() == [
        "geometry",
        "solver",
    ]


def test_provider_list():

    registry = ProviderRegistry()

    geometry = GeometryProvider()

    registry.register(geometry)

    manager = ProviderManager(registry)

    assert manager.providers("geometry") == [
        geometry
    ]


def test_manager_available_providers():

    registry = ProviderRegistry()

    geometry = GeometryProvider()

    registry.register(geometry)

    manager = ProviderManager(registry)

    assert manager.available_providers() == [
        geometry
    ]
