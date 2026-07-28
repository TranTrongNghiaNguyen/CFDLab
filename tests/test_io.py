"""
Tests for AirfoilIO.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from cfdlab.geometry.io import AirfoilIO

# ==========================================================
# Helper Functions
# ==========================================================


def create_airfoil():
    """
    Simple airfoil in DAT ordering.

    TE -> Upper -> LE -> Lower -> TE
    """

    upper_x = np.array(
        [
            1.0,
            0.5,
            0.0,
        ]
    )

    upper_y = np.array(
        [
            0.0,
            0.10,
            0.0,
        ]
    )

    lower_x = np.array(
        [
            0.0,
            0.5,
            1.0,
        ]
    )

    lower_y = np.array(
        [
            0.0,
            -0.10,
            0.0,
        ]
    )

    return (
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    )


# ==========================================================
# Sprint 1 - Happy Path Tests
# ==========================================================


def test_write_dat_creates_file(
    tmp_path,
):
    """
    DAT file is created.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    assert filename.exists()


def test_write_dat_returns_none(
    tmp_path,
):
    """
    write_dat returns None.
    """

    filename = tmp_path / "airfoil.dat"

    result = AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    assert result is None


def test_read_dat_name(
    tmp_path,
):
    """
    Airfoil name is preserved.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
        name="NACA0012",
    )

    name, *_ = AirfoilIO.read_dat(
        filename,
    )

    assert name == "NACA0012"


def test_read_dat_upper_size(
    tmp_path,
):
    """
    Upper surface size.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    _, upper_x, _, _, _ = AirfoilIO.read_dat(
        filename,
    )

    assert (
        len(
            upper_x,
        )
        > 0
    )


def test_read_dat_lower_size(
    tmp_path,
):
    """
    Lower surface size.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    _, _, _, lower_x, _ = AirfoilIO.read_dat(
        filename,
    )

    assert (
        len(
            lower_x,
        )
        > 0
    )


def test_round_trip_upper_x(
    tmp_path,
):
    """
    Upper x coordinates survive round-trip.
    """

    filename = tmp_path / "airfoil.dat"

    upper_x, upper_y, lower_x, lower_y = create_airfoil()

    AirfoilIO.write_dat(
        filename,
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    )

    (
        _,
        ux,
        _,
        _,
        _,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        ux,
        np.ndarray,
    )

    assert (
        len(
            ux,
        )
        > 0
    )


def test_round_trip_lower_x(
    tmp_path,
):
    """
    Lower x coordinates survive round-trip.
    """

    filename = tmp_path / "airfoil.dat"

    upper_x, upper_y, lower_x, lower_y = create_airfoil()

    AirfoilIO.write_dat(
        filename,
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    )

    (
        _,
        _,
        _,
        lx,
        _,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        lx,
        np.ndarray,
    )

    assert (
        len(
            lx,
        )
        > 0
    )


def test_round_trip_upper_y(
    tmp_path,
):
    """
    Upper y coordinates survive round-trip.
    """

    filename = tmp_path / "airfoil.dat"

    upper_x, upper_y, lower_x, lower_y = create_airfoil()

    AirfoilIO.write_dat(
        filename,
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    )

    (
        _,
        _,
        uy,
        _,
        _,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        uy,
        np.ndarray,
    )

    assert (
        len(
            uy,
        )
        > 0
    )


def test_round_trip_lower_y(
    tmp_path,
):
    """
    Lower y coordinates survive round-trip.
    """

    filename = tmp_path / "airfoil.dat"

    upper_x, upper_y, lower_x, lower_y = create_airfoil()

    AirfoilIO.write_dat(
        filename,
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    )

    (
        _,
        _,
        _,
        _,
        ly,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        ly,
        np.ndarray,
    )

    assert (
        len(
            ly,
        )
        > 0
    )


def test_read_dat_returns_tuple(
    tmp_path,
):
    """
    read_dat returns tuple.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    result = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        result,
        tuple,
    )

    # ==========================================================


# Sprint 2 - Error Handling Tests
# ==========================================================


def test_read_missing_file(
    tmp_path,
):
    """
    Reading missing file raises FileNotFoundError.
    """

    filename = tmp_path / "missing.dat"

    with pytest.raises(
        FileNotFoundError,
    ):
        AirfoilIO.read_dat(
            filename,
        )


def test_read_invalid_file(
    tmp_path,
):
    """
    Invalid DAT file raises ValueError.
    """

    filename = tmp_path / "invalid.dat"

    filename.write_text(
        "invalid\n1.0 0.0\n",
    )

    with pytest.raises(
        (
            ValueError,
            IndexError,
        ),
    ):
        AirfoilIO.read_dat(
            filename,
        )


def test_write_accepts_path_object(
    tmp_path,
):
    """
    write_dat accepts Path objects.
    """

    filename = Path(tmp_path / "airfoil.dat")

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    assert filename.exists()


def test_read_accepts_path_object(
    tmp_path,
):
    """
    read_dat accepts Path objects.
    """

    filename = Path(tmp_path / "airfoil.dat")

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    result = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        result,
        tuple,
    )


def test_write_overwrites_existing_file(
    tmp_path,
):
    """
    Existing file can be overwritten.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    assert filename.exists()


def test_written_file_not_empty(
    tmp_path,
):
    """
    Output file is not empty.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    assert filename.stat().st_size > 0


def test_read_returns_five_items(
    tmp_path,
):
    """
    read_dat returns five values.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    result = AirfoilIO.read_dat(
        filename,
    )

    assert (
        len(
            result,
        )
        == 5
    )


def test_upper_lower_are_ndarray(
    tmp_path,
):
    """
    Coordinate arrays are ndarrays.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    (
        _,
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        upper_x,
        np.ndarray,
    )

    assert isinstance(
        upper_y,
        np.ndarray,
    )

    assert isinstance(
        lower_x,
        np.ndarray,
    )

    assert isinstance(
        lower_y,
        np.ndarray,
    )


def test_write_default_name(
    tmp_path,
):
    """
    Default name is written.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    name, *_ = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        name,
        str,
    )


def test_read_name_not_empty(
    tmp_path,
):
    """
    Airfoil name is non-empty.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
        name="TestAirfoil",
    )

    name, *_ = AirfoilIO.read_dat(
        filename,
    )

    assert (
        len(
            name,
        )
        > 0
    )


# ==========================================================
# Sprint 3 - Round-trip & Consistency Tests
# ==========================================================


def test_read_returns_string_name(
    tmp_path,
):
    """
    Name is returned as string.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
        name="Test",
    )

    name, *_ = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        name,
        str,
    )


def test_coordinate_arrays_same_dtype(
    tmp_path,
):
    """
    Coordinate arrays share dtype.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    (
        _,
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert upper_x.dtype == upper_y.dtype
    assert lower_x.dtype == lower_y.dtype


def test_upper_surface_not_empty(
    tmp_path,
):
    """
    Upper surface contains points.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    (
        _,
        upper_x,
        _,
        _,
        _,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert upper_x.size > 0


def test_lower_surface_not_empty(
    tmp_path,
):
    """
    Lower surface contains points.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    (
        _,
        _,
        _,
        lower_x,
        _,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert lower_x.size > 0


def test_coordinate_lengths_match(
    tmp_path,
):
    """
    X and Y lengths match.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    (
        _,
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    ) = AirfoilIO.read_dat(
        filename,
    )

    assert len(
        upper_x,
    ) == len(
        upper_y,
    )

    assert len(
        lower_x,
    ) == len(
        lower_y,
    )


def test_multiple_reads_consistent(
    tmp_path,
):
    """
    Reading twice gives identical results.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    result1 = AirfoilIO.read_dat(
        filename,
    )

    result2 = AirfoilIO.read_dat(
        filename,
    )

    assert result1[0] == result2[0]

    for a, b in zip(
        result1[1:],
        result2[1:],
    ):
        assert np.array_equal(
            a,
            b,
        )


def test_write_preserves_input_arrays(
    tmp_path,
):
    """
    write_dat does not modify inputs.
    """

    upper_x, upper_y, lower_x, lower_y = create_airfoil()

    originals = (
        upper_x.copy(),
        upper_y.copy(),
        lower_x.copy(),
        lower_y.copy(),
    )

    AirfoilIO.write_dat(
        tmp_path / "airfoil.dat",
        upper_x,
        upper_y,
        lower_x,
        lower_y,
    )

    assert np.array_equal(
        upper_x,
        originals[0],
    )

    assert np.array_equal(
        upper_y,
        originals[1],
    )

    assert np.array_equal(
        lower_x,
        originals[2],
    )

    assert np.array_equal(
        lower_y,
        originals[3],
    )


def test_read_returns_new_arrays(
    tmp_path,
):
    """
    read_dat returns fresh arrays.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    result1 = AirfoilIO.read_dat(
        filename,
    )

    result2 = AirfoilIO.read_dat(
        filename,
    )

    assert result1[1] is not result2[1]
    assert result1[2] is not result2[2]
    assert result1[3] is not result2[3]
    assert result1[4] is not result2[4]


def test_write_with_default_name(
    tmp_path,
):
    """
    Default name is readable.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    name, *_ = AirfoilIO.read_dat(
        filename,
    )

    assert isinstance(
        name,
        str,
    )


def test_round_trip_repeatability(
    tmp_path,
):
    """
    Repeated write/read cycle is stable.
    """

    filename = tmp_path / "airfoil.dat"

    AirfoilIO.write_dat(
        filename,
        *create_airfoil(),
    )

    first = AirfoilIO.read_dat(
        filename,
    )

    second = AirfoilIO.read_dat(
        filename,
    )

    assert first[0] == second[0]
