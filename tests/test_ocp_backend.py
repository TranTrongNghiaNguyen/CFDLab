# ==========================================================
# Sprint G11.1 - OCP Backend Functional
# ==========================================================

from OCP.TopoDS import TopoDS_Shape
from OCP.STEPControl import STEPControl_Reader


def test_import_topods_shape():
    assert TopoDS_Shape is not None


def test_import_step_reader():
    assert STEPControl_Reader is not None


def test_create_step_reader():
    reader = STEPControl_Reader()

    assert reader is not None


def test_create_empty_shape():
    shape = TopoDS_Shape()

    assert shape is not None


def test_multiple_readers():
    readers = [STEPControl_Reader() for _ in range(5)]

    assert len(readers) == 5


def test_multiple_shapes():
    shapes = [TopoDS_Shape() for _ in range(5)]

    assert len(shapes) == 5