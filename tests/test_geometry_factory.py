from pathlib import Path

from OCP.TopoDS import TopoDS_Shape

from cfdlab.cad.factory import GeometryFactory
from cfdlab.cad.model import GeometryModel
from cfdlab.cad.step_io import STEPIO


# ==========================================================
# Sprint G10.1 - GeometryFactory Functional
# ==========================================================

def test_create_factory():
    factory = GeometryFactory()

    assert factory is not None


def test_create_geometry_model():
    factory = GeometryFactory()

    model = factory.create("Wing")

    assert isinstance(model, GeometryModel)


def test_model_name():
    factory = GeometryFactory()

    model = factory.create("Wing")

    assert model.name == "Wing"


def test_create_two_models():
    factory = GeometryFactory()

    m1 = factory.create("Wing")
    m2 = factory.create("Tail")

    assert m1.name == "Wing"
    assert m2.name == "Tail"


def test_create_returns_new_instance():
    factory = GeometryFactory()

    m1 = factory.create("Wing")
    m2 = factory.create("Wing")

    assert m1 is not m2


def test_multiple_factory_instances():
    f1 = GeometryFactory()
    f2 = GeometryFactory()

    assert f1 is not f2

# ==========================================================
# Sprint G10.2 - GeometryFactory Robustness
# ==========================================================

from cfdlab.cad.factory import GeometryFactory


def test_create_empty_name():
    factory = GeometryFactory()

    model = factory.create("")

    assert model.name == ""


def test_create_none_name():
    factory = GeometryFactory()

    model = factory.create(None)

    assert model.name is None


def test_create_many_models():
    factory = GeometryFactory()

    models = [factory.create(f"Model{i}") for i in range(10)]

    assert len(models) == 10


def test_create_same_name_multiple_times():
    factory = GeometryFactory()

    m1 = factory.create("Wing")
    m2 = factory.create("Wing")

    assert m1 is not m2


def test_factory_reusable():
    factory = GeometryFactory()

    for i in range(5):
        model = factory.create(f"M{i}")
        assert model.name == f"M{i}"


def test_factory_stateless():
    factory = GeometryFactory()

    m1 = factory.create("Wing")
    m2 = factory.create("Tail")

    assert m1.name == "Wing"
    assert m2.name == "Tail"


def test_create_geometry_model_from_topods_shape():
    io = STEPIO()

    shape = io.read(Path("tests/data/cad/box.step"))

    assert isinstance(shape, TopoDS_Shape)

    factory = GeometryFactory()

    model = factory.create(shape)

    assert isinstance(model, GeometryModel)
    assert model.geometry is shape


from pathlib import Path

from cfdlab.cad.factory import GeometryFactory
from cfdlab.cad.step_io import STEPIO


def test_create_geometry_model_with_metadata():
    io = STEPIO()
    shape = io.read(Path("tests/data/cad/box.step"))

    factory = GeometryFactory()

    model = factory.create(
        geometry=shape,
        name="box",
        source="tests/data/cad/box.step",
    )

    assert model.name == "box"
    assert model.source == "tests/data/cad/box.step"
    assert model.geometry is shape