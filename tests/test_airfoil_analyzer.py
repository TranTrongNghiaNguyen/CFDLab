"""
Tests for AirfoilAnalyzer.
"""

from __future__ import annotations

import numpy as np
import pytest

from cfdlab.geometry import Airfoil
from cfdlab.geometry.airfoil_analyzer import AirfoilAnalyzer


def create_airfoil():
    """
    Create a NACA2412 airfoil.
    """

    airfoil = Airfoil.naca(
        "2412",
        n_points=401,
    )

    upper = np.column_stack(
        (
            airfoil.upper_x,
            airfoil.upper_y,
        )
    )

    lower = np.column_stack(
        (
            airfoil.lower_x,
            airfoil.lower_y,
        )
    )

    return upper, lower


def test_chord():
    """
    Test chord length.
    """

    upper, lower = create_airfoil()

    chord = AirfoilAnalyzer.chord(
        upper,
        lower,
    )

    assert chord == pytest.approx(
        1.0,
        abs=1e-4,
    )


def test_maximum_thickness():
    """
    Test maximum thickness.
    """

    upper, lower = create_airfoil()

    thickness = AirfoilAnalyzer.maximum_thickness(
        upper,
        lower,
    )

    assert thickness == pytest.approx(
        0.12,
        abs=5e-4,
    )


def test_minimum_thickness():
    """
    Test minimum thickness.
    """

    upper, lower = create_airfoil()

    thickness = AirfoilAnalyzer.minimum_thickness(
        upper,
        lower,
    )

    assert thickness == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_thickness_ratio():
    """
    Test thickness ratio.
    """

    upper, lower = create_airfoil()

    ratio = AirfoilAnalyzer.thickness_ratio(
        upper,
        lower,
    )

    assert ratio == pytest.approx(
        0.12,
        abs=5e-4,
    )


def test_thickness_distribution():
    """
    Test thickness distribution.
    """

    upper, lower = create_airfoil()

    x, thickness = AirfoilAnalyzer.thickness_distribution(
        upper,
        lower,
    )

    assert len(x) == len(thickness)

    assert len(x) == len(upper)


def test_maximum_thickness_location():
    """
    Test maximum thickness location.
    """

    upper, lower = create_airfoil()

    x, t = AirfoilAnalyzer.maximum_thickness_location(
        upper,
        lower,
    )

    assert 0.2 < x < 0.4

    assert t > 0.1


def test_maximum_camber():
    """
    Test maximum camber.
    """

    upper, lower = create_airfoil()

    camber = AirfoilAnalyzer.maximum_camber(
        upper,
        lower,
    )

    assert camber == pytest.approx(
        0.02,
        abs=5e-4,
    )


def test_minimum_camber():
    """
    Test minimum camber.
    """

    upper, lower = create_airfoil()

    camber = AirfoilAnalyzer.minimum_camber(
        upper,
        lower,
    )

    assert camber == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_camber_distribution():
    """
    Test camber distribution.
    """

    upper, lower = create_airfoil()

    x, camber = AirfoilAnalyzer.camber_distribution(
        upper,
        lower,
    )

    assert len(x) == len(camber)

    assert len(x) == len(upper)


def test_maximum_camber_location():
    """
    Test maximum camber location.
    """

    upper, lower = create_airfoil()

    x, c = AirfoilAnalyzer.maximum_camber_location(
        upper,
        lower,
    )

    assert 0.3 < x < 0.6

    assert c > 0.01


def test_thickness_distribution_returns_copy():
    """
    Thickness distribution returns copies.
    """

    upper, lower = create_airfoil()

    x, thickness = AirfoilAnalyzer.thickness_distribution(
        upper,
        lower,
    )

    x[0] = 999.0
    thickness[0] = 999.0

    x2, thickness2 = AirfoilAnalyzer.thickness_distribution(
        upper,
        lower,
    )

    assert x2[0] != 999.0
    assert thickness2[0] != 999.0


def test_camber_distribution_returns_copy():
    """
    Camber distribution returns copies.
    """

    upper, lower = create_airfoil()

    x, camber = AirfoilAnalyzer.camber_distribution(
        upper,
        lower,
    )

    x[0] = 999.0
    camber[0] = 999.0

    x2, camber2 = AirfoilAnalyzer.camber_distribution(
        upper,
        lower,
    )

    assert x2[0] != 999.0
    assert camber2[0] != 999.0


def test_thickness_ratio_positive():
    """
    Thickness ratio is positive.
    """

    upper, lower = create_airfoil()

    ratio = AirfoilAnalyzer.thickness_ratio(
        upper,
        lower,
    )

    assert ratio > 0.0


def test_maximum_thickness_positive():
    """
    Maximum thickness is positive.
    """

    upper, lower = create_airfoil()

    thickness = AirfoilAnalyzer.maximum_thickness(
        upper,
        lower,
    )

    assert thickness > 0.0


def test_maximum_camber_positive():
    """
    Maximum camber is positive.
    """

    upper, lower = create_airfoil()

    camber = AirfoilAnalyzer.maximum_camber(
        upper,
        lower,
    )

    assert camber > 0.0


def test_symmetric_airfoil_zero_camber():
    """
    NACA0012 has zero camber.
    """

    airfoil = Airfoil.naca(
        "0012",
        n_points=401,
    )

    upper = np.column_stack(
        (
            airfoil.upper_x,
            airfoil.upper_y,
        )
    )

    lower = np.column_stack(
        (
            airfoil.lower_x,
            airfoil.lower_y,
        )
    )

    camber = AirfoilAnalyzer.maximum_camber(
        upper,
        lower,
    )

    assert camber == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_flat_plate_zero_thickness():
    """
    Flat plate has zero thickness.
    """

    x = np.linspace(
        0.0,
        1.0,
        21,
    )

    upper = np.column_stack(
        (
            x,
            np.zeros_like(x),
        )
    )

    lower = upper.copy()

    thickness = AirfoilAnalyzer.maximum_thickness(
        upper,
        lower,
    )

    assert thickness == 0.0


def test_float32_arrays():
    """
    Float32 arrays are accepted.
    """

    upper, lower = create_airfoil()

    upper = upper.astype(np.float32)

    lower = lower.astype(np.float32)

    thickness = AirfoilAnalyzer.maximum_thickness(
        upper,
        lower,
    )

    assert thickness > 0.0


def test_integer_arrays():
    """
    Integer arrays are accepted.
    """

    upper = np.array(
        [
            [0, 1],
            [1, 1],
        ]
    )

    lower = np.array(
        [
            [0, 0],
            [1, 0],
        ]
    )

    thickness = AirfoilAnalyzer.maximum_thickness(
        upper,
        lower,
    )

    assert thickness == 1.0


def test_negative_coordinates():
    """
    Analyzer works with negative coordinates.
    """

    upper = np.array(
        [
            [-1.0, 1.0],
            [0.0, 1.0],
        ]
    )

    lower = np.array(
        [
            [-1.0, 0.0],
            [0.0, 0.0],
        ]
    )

    thickness = AirfoilAnalyzer.maximum_thickness(
        upper,
        lower,
    )

    assert thickness == 1.0
