from abc import ABC

import pytest

from cfdlab.cad.model import GeometryModel
from cfdlab.cad.provider import GeometryProvider


# ==========================================================
# Sprint G4.1 - GeometryProvider Functional
# ==========================================================

def test_provider_is_abstract():
    assert issubclass(GeometryProvider, ABC)


def test_cannot_instantiate_provider():
    with pytest.raises(TypeError):
        GeometryProvider()


class DummyProvider(GeometryProvider):
    """Simple provider used for testing."""

    def load(self):
        return [
            GeometryModel(name="Wing"),
            GeometryModel(name="Tail"),
        ]


def test_provider_load_returns_models():
    provider = DummyProvider()

    models = provider.load()

    assert len(models) == 2
    assert all(isinstance(model, GeometryModel) for model in models)


def test_provider_load_model_names():
    provider = DummyProvider()

    models = provider.load()

    assert models[0].name == "Wing"
    assert models[1].name == "Tail"

# ==========================================================
# Sprint G4.2 - GeometryProvider Robustness
# ==========================================================

def test_provider_returns_empty_list():
    class EmptyProvider(GeometryProvider):
        def load(self):
            return []

    provider = EmptyProvider()

    assert provider.load() == []


def test_provider_returns_new_list_each_call():
    class FreshProvider(GeometryProvider):
        def load(self):
            return []

    provider = FreshProvider()

    first = provider.load()
    second = provider.load()

    assert first is not second


def test_provider_can_return_single_model():
    class SingleProvider(GeometryProvider):
        def load(self):
            return [GeometryModel(name="Wing")]

    provider = SingleProvider()

    models = provider.load()

    assert len(models) == 1
    assert models[0].name == "Wing"


def test_provider_can_return_multiple_models():
    class MultiProvider(GeometryProvider):
        def load(self):
            return [
                GeometryModel(name="Wing"),
                GeometryModel(name="Tail"),
                GeometryModel(name="Body"),
            ]

    provider = MultiProvider()

    models = provider.load()

    assert len(models) == 3


def test_provider_returns_geometry_models():
    class TypedProvider(GeometryProvider):
        def load(self):
            return [
                GeometryModel(name="Wing"),
                GeometryModel(name="Tail"),
            ]

    provider = TypedProvider()

    assert all(
        isinstance(model, GeometryModel)
        for model in provider.load()
    )


def test_provider_load_called_multiple_times():
    class CounterProvider(GeometryProvider):
        def __init__(self):
            self.calls = 0

        def load(self):
            self.calls += 1
            return []

    provider = CounterProvider()

    provider.load()
    provider.load()
    provider.load()

    assert provider.calls == 3