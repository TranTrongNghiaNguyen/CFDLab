from cfdlab.cad.model import GeometryModel
from cfdlab.cad.repository import GeometryRepository
from cfdlab.cad.dataset import GeometryDataset


class DummyProvider:
    """Simple provider used for testing."""

    def load(self):
        return [
            GeometryModel(name="Wing"),
            GeometryModel(name="Tail"),
        ]


# ==========================================================
# Sprint G3.1 - GeometryDataset
# ==========================================================

def test_dataset_creation():
    provider = DummyProvider()

    dataset = GeometryDataset(provider)

    assert dataset is not None


def test_dataset_has_repository():
    provider = DummyProvider()

    dataset = GeometryDataset(provider)

    assert isinstance(dataset.repository(), GeometryRepository)


def test_load_models():
    provider = DummyProvider()

    dataset = GeometryDataset(provider)

    dataset.load()

    assert dataset.repository().count() == 2


def test_loaded_model_exists():
    provider = DummyProvider()

    dataset = GeometryDataset(provider)

    dataset.load()

    assert dataset.repository().exists("Wing")


def test_clear_dataset():
    provider = DummyProvider()

    dataset = GeometryDataset(provider)

    dataset.load()
    dataset.clear()

    assert dataset.repository().count() == 0


def test_reload_dataset():
    provider = DummyProvider()

    dataset = GeometryDataset(provider)

    dataset.load()
    dataset.reload()

    assert dataset.repository().count() == 2


def test_repository_identity():
    provider = DummyProvider()

    dataset = GeometryDataset(provider)

    repo1 = dataset.repository()
    repo2 = dataset.repository()

    assert repo1 is repo2


def test_load_twice_does_not_duplicate():
    provider = DummyProvider()

    dataset = GeometryDataset(provider)

    dataset.load()
    dataset.load()

    assert dataset.repository().count() == 2

# ==========================================================
# Sprint G3.2 - GeometryDataset Robustness
# ==========================================================

import pytest


class EmptyProvider:
    """Provider that returns no models."""

    def load(self):
        return []


class DuplicateProvider:
    """Provider that returns duplicate model names."""

    def load(self):
        return [
            GeometryModel(name="Wing"),
            GeometryModel(name="Wing"),
        ]


class FailingProvider:
    """Provider that always fails."""

    def load(self):
        raise RuntimeError("Load failed")


def test_clear_empty_dataset():
    dataset = GeometryDataset(DummyProvider())

    dataset.clear()

    assert dataset.repository().count() == 0


def test_reload_empty_dataset():
    dataset = GeometryDataset(DummyProvider())

    dataset.reload()

    assert dataset.repository().count() == 2


def test_reload_twice():
    dataset = GeometryDataset(DummyProvider())

    dataset.reload()
    dataset.reload()

    assert dataset.repository().count() == 2


def test_clear_then_load():
    dataset = GeometryDataset(DummyProvider())

    dataset.clear()
    dataset.load()

    assert dataset.repository().count() == 2


def test_empty_provider():
    dataset = GeometryDataset(EmptyProvider())

    dataset.load()

    assert dataset.repository().count() == 0


def test_duplicate_names():
    dataset = GeometryDataset(DuplicateProvider())

    dataset.load()

    assert dataset.repository().count() == 1


def test_provider_exception():
    dataset = GeometryDataset(FailingProvider())

    with pytest.raises(RuntimeError):
        dataset.load()


def test_repository_identity_after_reload():
    dataset = GeometryDataset(DummyProvider())

    repo = dataset.repository()

    dataset.reload()

    assert dataset.repository() is repo