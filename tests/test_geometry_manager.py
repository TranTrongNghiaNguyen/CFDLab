import pytest

from cfdlab.cad.manager import GeometryManager
from cfdlab.cad.provider import GeometryProvider
from cfdlab.cad.model import GeometryModel


class DummyProvider(GeometryProvider):
    def load(self):
        return [
            GeometryModel(name="Wing"),
            GeometryModel(name="Tail"),
        ]


# ==========================================================
# Sprint G5.1 - GeometryManager Functional
# ==========================================================

def test_create_manager():
    manager = GeometryManager(DummyProvider())

    assert manager is not None


def test_load_models():
    manager = GeometryManager(DummyProvider())

    manager.load()

    assert manager.count() == 2


def test_get_model():
    manager = GeometryManager(DummyProvider())

    manager.load()

    model = manager.get("Wing")

    assert model.name == "Wing"


def test_exists():
    manager = GeometryManager(DummyProvider())

    manager.load()

    assert manager.exists("Wing")
    assert not manager.exists("Body")


def test_list_models():
    manager = GeometryManager(DummyProvider())

    manager.load()

    assert manager.list() == ["Wing", "Tail"]


def test_count_models():
    manager = GeometryManager(DummyProvider())

    manager.load()

    assert manager.count() == 2


def test_remove_model():
    manager = GeometryManager(DummyProvider())

    manager.load()

    manager.remove("Wing")

    assert not manager.exists("Wing")
    assert manager.count() == 1


def test_clear_manager():
    manager = GeometryManager(DummyProvider())

    manager.load()

    manager.clear()

    assert manager.count() == 0

# ==========================================================
# Sprint G5.3 - GeometryManager Robustness
# ==========================================================

class EmptyProvider(GeometryProvider):
    def load(self):
        return []


def test_clear_empty_manager():
    manager = GeometryManager(EmptyProvider())

    manager.clear()

    assert manager.count() == 0


def test_load_empty_provider():
    manager = GeometryManager(EmptyProvider())

    manager.load()

    assert manager.count() == 0


def test_load_twice_does_not_duplicate():
    manager = GeometryManager(DummyProvider())

    manager.load()
    manager.load()

    assert manager.count() == 2


def test_remove_nonexistent_model():
    manager = GeometryManager(DummyProvider())

    manager.load()

    manager.remove("Body")

    assert manager.count() == 2


def test_get_nonexistent_model():
    manager = GeometryManager(DummyProvider())

    manager.load()

    assert manager.get("Body") is None


def test_exists_after_remove():
    manager = GeometryManager(DummyProvider())

    manager.load()

    manager.remove("Wing")

    assert not manager.exists("Wing")


def test_clear_after_load():
    manager = GeometryManager(DummyProvider())

    manager.load()

    manager.clear()

    assert manager.count() == 0


def test_clear_multiple_times():
    manager = GeometryManager(DummyProvider())

    manager.load()

    manager.clear()
    manager.clear()

    assert manager.count() == 0

from pathlib import Path

from cfdlab.cad.factory import GeometryFactory
from cfdlab.cad.manager import GeometryManager
from cfdlab.cad.model import GeometryModel
from cfdlab.cad.step_io import STEPIO
from cfdlab.cad.step_provider import STEPProvider


def test_import_step_file_returns_geometry_model():
    provider = STEPProvider(STEPIO(), GeometryFactory())

    manager = GeometryManager(provider)

    model = manager.import_file(Path("tests/data/cad/box.step"))

    assert isinstance(model, GeometryModel)
    assert model.geometry is not None


from pathlib import Path

from cfdlab.cad.factory import GeometryFactory
from cfdlab.cad.manager import GeometryManager
from cfdlab.cad.step_io import STEPIO
from cfdlab.cad.step_provider import STEPProvider


def test_import_step_file_adds_model_to_repository():
    provider = STEPProvider(
        STEPIO(),
        GeometryFactory(),
    )

    manager = GeometryManager(provider)

    model = manager.import_file(
        Path("tests/data/cad/box.step")
    )

    assert manager.count() == 1
    assert manager.exists("box")

    loaded = manager.get("box")

    assert loaded is model