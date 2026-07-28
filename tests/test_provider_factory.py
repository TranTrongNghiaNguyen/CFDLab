from cfdlab.providers import ProviderFactory
from cfdlab.providers import ProviderRegistry


def test_factory():

    registry = ProviderFactory.create()

    assert isinstance(
        registry,
        ProviderRegistry,
    )