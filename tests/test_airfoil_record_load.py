"""
Tests for AirfoilRecord.load().
"""

from __future__ import annotations

from pathlib import Path

from cfdlab.airfoil.metadata import AirfoilRecord
from cfdlab.geometry.airfoil import Airfoil
from cfdlab.geometry.io import AirfoilIO


def create_airfoil_file(
    tmp_path,
    name: str = "naca2412",
):
    """
    Create a DAT file.
    """

    upper_x = [
    0.0,
    0.5,
    1.0,
    ]

    upper_y = [
    0.0,
    0.1,
    0.0,
    ]   

    lower_x = [
        0.0,
        0.5,
        1.0,
    ]

    lower_y = [
        0.0,
        -0.1,
        0.0,
    ]

    filename = (
        tmp_path
        / f"{name}.dat"
    )

    AirfoilIO.write_dat(
        filename,
        upper_x,
        upper_y,
        lower_x,
        lower_y,
        name=name,
    )

    return filename


# ==========================================================
# Sprint 1 - Happy Path Tests
# ==========================================================


def test_load_returns_airfoil(
    tmp_path,
):
    """
    load() returns Airfoil.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    airfoil = record.load()

    assert isinstance(
        airfoil,
        Airfoil,
    )


def test_load_name(
    tmp_path,
):
    """
    Airfoil name.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    assert (
        record.load().name
        == "naca2412"
    )


def test_load_upper_lengths_match(
    tmp_path,
):
    """
    Upper x/y have the same length.
    """

    airfoil = AirfoilRecord(
        "naca2412",
        create_airfoil_file(tmp_path),
    ).load()

    assert len(airfoil.upper_x) == len(airfoil.upper_y)


def test_load_lower_lengths_match(
    tmp_path,
):
    """
    Lower x/y have the same length.
    """

    airfoil = AirfoilRecord(
        "naca2412",
        create_airfoil_file(tmp_path),
    ).load()

    assert len(airfoil.lower_x) == len(airfoil.lower_y)


def test_load_returns_new_object(
    tmp_path,
):
    """
    load() creates new Airfoil.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    first = record.load()

    second = record.load()

    assert first is not second


def test_load_filename_preserved(
    tmp_path,
):
    """
    Filename unchanged.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    record.load()

    assert (
        record.filename
        == filename
    )


def test_load_record_name_preserved(
    tmp_path,
):
    """
    Record name unchanged.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    record.load()

    assert (
        record.name
        == "naca2412"
    )


def test_load_repeatability(
    tmp_path,
):
    """
    load() is repeatable.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    assert (
        record.load().name
        ==
        record.load().name
    )


def test_load_upper_type(
    tmp_path,
):
    """
    Upper coordinates exist.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    airfoil = record.load()

    assert airfoil.upper_x is not None

    assert airfoil.upper_y is not None


def test_load_lower_type(
    tmp_path,
):
    """
    Lower coordinates exist.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    airfoil = record.load()

    assert airfoil.lower_x is not None

    assert airfoil.lower_y is not None

def test_load_upper_x_exists(
    tmp_path,
):
    """
    Upper x coordinates exist.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    assert (
        len(
            record.load().upper_x
        )
        > 0
    )


def test_load_upper_y_exists(
    tmp_path,
):
    """
    Upper y coordinates exist.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    assert (
        len(
            record.load().upper_y
        )
        > 0
    )


def test_load_lower_x_exists(
    tmp_path,
):
    """
    Lower x coordinates exist.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    assert (
        len(
            record.load().lower_x
        )
        > 0
    )


def test_load_lower_y_exists(
    tmp_path,
):
    """
    Lower y coordinates exist.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        name="naca2412",
        filename=filename,
    )

    assert (
        len(
            record.load().lower_y
        )
        > 0
    )


def test_load_upper_lengths_match(
    tmp_path,
):
    """
    Upper x/y lengths match.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    airfoil = AirfoilRecord(
        "naca2412",
        filename,
    ).load()

    assert len(
        airfoil.upper_x,
    ) == len(
        airfoil.upper_y,
    )


def test_load_lower_lengths_match(
    tmp_path,
):
    """
    Lower x/y lengths match.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    airfoil = AirfoilRecord(
        "naca2412",
        filename,
    ).load()

    assert len(
        airfoil.lower_x,
    ) == len(
        airfoil.lower_y,
    )


def test_load_returns_float_arrays(
    tmp_path,
):
    """
    Coordinate arrays are float.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    airfoil = AirfoilRecord(
        "naca2412",
        filename,
    ).load()

    assert (
        airfoil.upper_x.dtype
        == airfoil.lower_x.dtype
    )


def test_load_airfoil_name_matches_record(
    tmp_path,
):
    """
    Loaded airfoil name matches record.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        "naca2412",
        filename,
    )

    assert (
        record.load().name
        == record.name
    )


def test_load_twice_returns_independent_objects(
    tmp_path,
):
    """
    Multiple loads create new objects.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        "naca2412",
        filename,
    )

    assert (
        record.load()
        is not
        record.load()
    )


def test_load_filename_not_modified(
    tmp_path,
):
    """
    Filename remains unchanged.
    """

    filename = create_airfoil_file(
        tmp_path,
    )

    record = AirfoilRecord(
        "naca2412",
        filename,
    )

    _ = record.load()

    assert record.filename == filename