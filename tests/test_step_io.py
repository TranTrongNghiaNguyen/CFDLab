import pytest

from cfdlab.cad.step_io import STEPIO

from pathlib import Path

from OCP.TopoDS import TopoDS_Shape


# ==========================================================
# Sprint G8.1 - STEPIO Functional
# ==========================================================

def test_create_step_io():
    io = STEPIO()

    assert io is not None


def test_read_nonexistent_file():
    io = STEPIO()

    with pytest.raises(ValueError):
        io.read("wing.step")


def test_write_not_implemented():
    io = STEPIO()

    with pytest.raises(NotImplementedError):
        io.write("wing.step", None)


def test_read_uppercase_extension():
    io = STEPIO()

    with pytest.raises(ValueError):
        io.read("wing.STEP")


def test_read_stp_extension():
    io = STEPIO()

    with pytest.raises(ValueError):
        io.read("wing.stp")


def test_write_stp_extension():
    io = STEPIO()

    with pytest.raises(NotImplementedError):
        io.write("wing.stp", None)

# ==========================================================
# Sprint G8.2 - STEPIO Robustness
# ==========================================================

def test_read_empty_filename():
    io = STEPIO()

    with pytest.raises(ValueError):
        io.read("")


def test_write_empty_filename():
    io = STEPIO()

    with pytest.raises(NotImplementedError):
        io.write("", None)


def test_read_none_filename():
    io = STEPIO()

    with pytest.raises(ValueError):
        io.read(None)


def test_write_none_filename():
    io = STEPIO()

    with pytest.raises(NotImplementedError):
        io.write(None, None)


def test_read_multiple_times():
    io = STEPIO()

    with pytest.raises(ValueError):
        io.read("wing.step")

    with pytest.raises(ValueError):
        io.read("wing.stp")


def test_write_multiple_times():
    io = STEPIO()

    with pytest.raises(NotImplementedError):
        io.write("wing.step", None)

    with pytest.raises(NotImplementedError):
        io.write("wing.stp", None)

def test_read_box_step_returns_topods_shape():
    io = STEPIO()

    shape = io.read(Path("tests/data/cad/box.step"))

    assert isinstance(shape, TopoDS_Shape)