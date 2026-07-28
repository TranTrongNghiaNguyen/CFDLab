import pytest

from cfdlab.cad.io import GeometryIO


# ==========================================================
# Sprint G7.1 - GeometryIO Functional
# ==========================================================

def test_create_io():
    io = GeometryIO()

    assert io is not None


def test_read_not_implemented():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.read("wing.step")


def test_write_not_implemented():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.write("wing.step", None)


def test_read_iges_not_implemented():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.read("wing.iges")


def test_read_stl_not_implemented():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.read("wing.stl")


def test_write_stl_not_implemented():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.write("wing.stl", None)

# ==========================================================
# Sprint G7.2 - GeometryIO Robustness
# ==========================================================

def test_read_empty_filename():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.read("")


def test_write_empty_filename():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.write("", None)


def test_read_none_filename():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.read(None)


def test_write_none_filename():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.write(None, None)


def test_read_multiple_times():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.read("wing.step")

    with pytest.raises(NotImplementedError):
        io.read("tail.step")


def test_write_multiple_times():
    io = GeometryIO()

    with pytest.raises(NotImplementedError):
        io.write("wing.step", None)

    with pytest.raises(NotImplementedError):
        io.write("tail.step", None)