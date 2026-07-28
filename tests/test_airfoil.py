"""
Tests for the Airfoil class.
"""

from __future__ import annotations

import pytest

from cfdlab.geometry import Airfoil


def test_naca_creation():
    """
    Test NACA airfoil creation.
    """

    airfoil = Airfoil.naca("2412")

    assert airfoil.name == "NACA2412"


def test_upper_surface_size():
    """
    Test upper surface size.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=101,
    )

    assert len(airfoil.upper_x) == 101

    assert len(airfoil.upper_y) == 101


def test_lower_surface_size():
    """
    Test lower surface size.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=101,
    )

    assert len(airfoil.lower_x) == 101

    assert len(airfoil.lower_y) == 101


def test_leading_edge():
    """
    Test leading-edge coordinates.
    """

    airfoil = Airfoil.naca("2412")

    x, y = airfoil.leading_edge()

    assert x == pytest.approx(
        0.0,
        abs=1e-12,
    )

    assert y == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_chord():
    """
    Test chord length.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=401,
    )

    assert airfoil.chord() == pytest.approx(
        1.0,
        abs=1e-4,
    )


def test_relative_thickness():
    """
    Test relative thickness.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=401,
    )

    assert airfoil.relative_thickness() == pytest.approx(
        0.12,
        abs=1e-3,
    )


def test_trailing_edge():
    """
    Test trailing-edge coordinates.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=401,
    )

    x, y = airfoil.trailing_edge()

    assert x == pytest.approx(
        1.0,
        abs=1e-12,
    )

    assert y == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_upper_surface():
    """
    Test upper surface.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    x, y = airfoil.upper_surface()

    assert len(x) == len(y)


def test_lower_surface():
    """
    Test lower surface.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    x, y = airfoil.lower_surface()

    assert len(x) == len(y)


def test_repr():
    """
    Test object representation.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    assert "NACA2412" in repr(airfoil)


def test_x_property():
    """
    Test compatibility x property.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    assert airfoil.x is airfoil.upper_x


def test_y_property():
    """
    Test compatibility y property.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    assert airfoil.y is airfoil.upper_y


def test_translate_returns_new_object():
    """
    Translation returns a new Airfoil.
    """

    # Arrange
    airfoil = Airfoil.naca("2412")

    # Act
    translated = airfoil.translate(
        dx=1.0,
        dy=2.0,
    )

    # Assert
    assert translated is not airfoil


def test_translate_preserves_name():
    """
    Translation preserves airfoil name.
    """

    # Arrange
    airfoil = Airfoil.naca("2412")

    # Act
    translated = airfoil.translate(dx=1.0)

    # Assert
    assert translated.name == airfoil.name


def test_translate_does_not_modify_original():
    """
    Translation does not modify original object.
    """

    # Arrange
    airfoil = Airfoil.naca("2412")

    x_before = airfoil.upper_x.copy()

    # Act
    _ = airfoil.translate(dx=5.0)

    # Assert
    assert (airfoil.upper_x == x_before).all()


def test_scale_returns_new_object():
    """
    Scale returns a new Airfoil.
    """

    # Arrange
    airfoil = Airfoil.naca("2412")

    # Act
    scaled = airfoil.scale(
        sx=2.0,
        sy=2.0,
    )

    # Assert
    assert scaled is not airfoil


def test_rotate_preserves_chord():
    """
    Rotation preserves chord length.
    """

    # Arrange
    airfoil = Airfoil.naca(
        "2412",
        n_points=401,
    )

    # Act
    rotated = airfoil.rotate(
        angle=37.0,
    )

    # Assert
    assert rotated.chord() == pytest.approx(
        airfoil.chord(),
        abs=1e-12,
    )


def test_rotate_returns_new_object():
    """
    Rotation returns a new object.
    """

    # Arrange
    airfoil = Airfoil.naca("2412")

    # Act
    rotated = airfoil.rotate(
        angle=20,
    )

    # Assert
    assert rotated is not airfoil


def test_mirror_x_returns_new_object():
    """
    Mirror-x returns a new object.
    """

    # Arrange
    airfoil = Airfoil.naca("2412")

    # Act
    mirror = airfoil.mirror_x()

    # Assert
    assert mirror is not airfoil


def test_mirror_y_returns_new_object():
    """
    Mirror-y returns a new object.
    """

    # Arrange
    airfoil = Airfoil.naca("2412")

    # Act
    mirror = airfoil.mirror_y()

    # Assert
    assert mirror is not airfoil


def test_resample_returns_new_object():
    """
    Resampling returns a new object.
    """

    # Arrange
    airfoil = Airfoil.naca(
        "2412",
        n_points=80,
    )

    # Act
    new_airfoil = airfoil.resample(
        n_points=300,
    )

    # Assert
    assert new_airfoil is not airfoil


def test_resample_preserves_name():
    """
    Resampling preserves airfoil name.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=80,
    )

    new_airfoil = airfoil.resample(
        n_points=300,
    )

    assert new_airfoil.name == airfoil.name


def test_resample_point_count():
    """
    Resampling changes point count.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=80,
    )

    new_airfoil = airfoil.resample(
        n_points=300,
    )

    assert len(new_airfoil.upper_x) == 300

    assert len(new_airfoil.lower_x) == 300


def test_resample_preserves_chord():
    """
    Resampling preserves chord.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=80,
    )

    new_airfoil = airfoil.resample(
        n_points=300,
    )

    assert new_airfoil.chord() == pytest.approx(
        airfoil.chord(),
        abs=1e-4,
    )


def test_resample_does_not_modify_original():
    """
    Resampling does not modify original object.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=80,
    )

    n = len(airfoil.upper_x)

    _ = airfoil.resample(
        n_points=300,
    )

    assert len(airfoil.upper_x) == n


def test_export_dat_creates_file(
    tmp_path,
):
    """
    Export creates DAT file.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    filename = tmp_path / "naca2412.dat"

    airfoil.export_dat(
        filename,
    )

    assert filename.exists()


def test_import_dat(
    tmp_path,
):
    """
    Import exported DAT file.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    filename = tmp_path / "airfoil.dat"

    airfoil.export_dat(
        filename,
    )

    imported = Airfoil.from_dat(
        filename,
    )

    assert imported.name == airfoil.name


def test_round_trip(
    tmp_path,
):
    """
    Export then import.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    filename = tmp_path / "roundtrip.dat"

    airfoil.export_dat(
        filename,
    )

    imported = Airfoil.from_dat(
        filename,
    )

    assert imported.chord() == pytest.approx(
        airfoil.chord(),
        abs=1e-12,
    )


def test_export_import_point_count(
    tmp_path,
):
    """
    Point count is preserved.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=150,
    )

    filename = tmp_path / "count.dat"

    airfoil.export_dat(
        filename,
    )

    imported = Airfoil.from_dat(
        filename,
    )

    assert len(imported.upper_x) == len(airfoil.upper_x)


def test_export_import_thickness(
    tmp_path,
):
    """
    Maximum thickness is preserved.
    """

    airfoil = Airfoil.naca(
        "2412",
    )

    filename = tmp_path / "thickness.dat"

    airfoil.export_dat(
        filename,
    )

    imported = Airfoil.from_dat(
        filename,
    )

    assert imported.maximum_thickness() == pytest.approx(
        airfoil.maximum_thickness(),
        abs=1e-12,
    )
