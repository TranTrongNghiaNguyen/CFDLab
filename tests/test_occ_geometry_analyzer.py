from pathlib import Path

from cfdlab.cad.factory import GeometryFactory
from cfdlab.cad.occ_geometry_analyzer import OCCGeometryAnalyzer
from cfdlab.cad.step_io import STEPIO
from cfdlab.cad.models.mass_properties import MassProperties

def test_occ_analyzer_returns_bounding_box():
    io = STEPIO()

    shape = io.read(
        Path("tests/data/cad/box.step")
    )

    model = GeometryFactory().create(
        name="box",
        geometry=shape,
    )

    analyzer = OCCGeometryAnalyzer()

    bbox = analyzer.bounding_box(model)

    assert bbox is not None


import pytest
from pathlib import Path

from cfdlab.cad.factory import GeometryFactory
from cfdlab.cad.occ_geometry_analyzer import OCCGeometryAnalyzer
from cfdlab.cad.step_io import STEPIO


def test_occ_analyzer_returns_box_bounds():
    io = STEPIO()

    shape = io.read(
        Path("tests/data/cad/box.step")
    )

    model = GeometryFactory().create(
        name="box",
        geometry=shape,
    )

    analyzer = OCCGeometryAnalyzer()

    xmin, ymin, zmin, xmax, ymax, zmax = analyzer.bounds(model)

    assert xmin == pytest.approx(-5.0, abs=1e-6)
    assert ymin == pytest.approx(-5.0, abs=1e-6)
    assert zmin == pytest.approx(-5.0, abs=1e-6)

    assert xmax == pytest.approx(5.0, abs=1e-6)
    assert ymax == pytest.approx(5.0, abs=1e-6)
    assert zmax == pytest.approx(5.0, abs=1e-6)


def test_occ_analyzer_returns_volume():
    io = STEPIO()

    shape = io.read(
        Path("tests/data/cad/box.step")
    )

    model = GeometryFactory().create(
        name="box",
        geometry=shape,
    )

    analyzer = OCCGeometryAnalyzer()

    volume = analyzer.volume(model)

    assert volume == pytest.approx(1000.0, abs=1e-6)


def test_occ_analyzer_returns_surface_area():
    io = STEPIO()

    shape = io.read(
        Path("tests/data/cad/box.step")
    )

    model = GeometryFactory().create(
        name="box",
        geometry=shape,
    )

    analyzer = OCCGeometryAnalyzer()

    area = analyzer.surface_area(model)

    assert area == pytest.approx(600.0, abs=1e-6)


def test_occ_analyzer_returns_mass_properties():
    io = STEPIO()

    shape = io.read(
        Path("tests/data/cad/box.step")
    )

    model = GeometryFactory().create(
        name="box",
        geometry=shape,
    )

    analyzer = OCCGeometryAnalyzer()

    props = analyzer.mass_properties(model)

    assert isinstance(props, MassProperties)

    assert props.volume == pytest.approx(1000.0, abs=1e-6)
    assert props.surface_area == pytest.approx(600.0, abs=1e-6)