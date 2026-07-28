import pytest

from cfdlab.cad.step_io import STEPIO
from cfdlab.cad.step_provider import STEPProvider

from pathlib import Path

from OCP.TopoDS import TopoDS_Shape


# ==========================================================
# Sprint G9.1 - STEPProvider Functional
# ==========================================================

def test_create_step_provider():
    io = STEPIO()

    provider = STEPProvider(io)

    assert provider is not None


def test_load_not_implemented():
    io = STEPIO()

    provider = STEPProvider(io)

    with pytest.raises(ValueError):
        provider.load("wing.step")


def test_accept_step_io():
    io = STEPIO()

    provider = STEPProvider(io)

    assert provider is not None


def test_multiple_instances():
    io = STEPIO()

    p1 = STEPProvider(io)
    p2 = STEPProvider(io)

    assert p1 is not p2


def test_load_multiple_times():
    io = STEPIO()

    provider = STEPProvider(io)

    with pytest.raises(ValueError):
        provider.load("wing.step")

    with pytest.raises(ValueError):
        provider.load("wing.stp")


def test_provider_is_geometry_provider():
    io = STEPIO()

    provider = STEPProvider(io)

    assert hasattr(provider, "load")

# ==========================================================
# Sprint G9.2 - STEPProvider Robustness
# ==========================================================

import pytest

from cfdlab.cad.step_io import STEPIO
from cfdlab.cad.step_provider import STEPProvider


def test_accept_none_io():
    provider = STEPProvider(None)

    assert provider is not None


def test_load_with_none_io():
    provider = STEPProvider(None)

    with pytest.raises(AttributeError):
        provider.load("wing.step")


def test_multiple_load_calls():
    io = STEPIO()
    
    provider = STEPProvider(io)

    for filename in ["wing.step", "wing.stp", "wing.STEP"]:
        with pytest.raises(ValueError):
            provider.load(filename)


def test_multiple_providers_same_io():
    io = STEPIO()

    providers = [STEPProvider(io) for _ in range(5)]

    assert len(providers) == 5


def test_multiple_providers_none_io():
    providers = [STEPProvider(None) for _ in range(5)]

    assert len(providers) == 5


def test_provider_keeps_reference():
    io = STEPIO()

    provider = STEPProvider(io)

    assert provider._io is io

def test_load_box_step_returns_topods_shape():
    io = STEPIO()
    provider = STEPProvider(io)

    shape = provider.load(Path("tests/data/cad/box.step"))

    assert isinstance(shape, TopoDS_Shape)

from pathlib import Path

from cfdlab.cad.factory import GeometryFactory
from cfdlab.cad.model import GeometryModel
from cfdlab.cad.step_io import STEPIO
from cfdlab.cad.step_provider import STEPProvider


def test_load_box_step_returns_geometry_model():
    io = STEPIO()
    factory = GeometryFactory()

    provider = STEPProvider(io, factory)

    model = provider.load(Path("tests/data/cad/box.step"))

    assert isinstance(model, GeometryModel)
    assert model.geometry is not None