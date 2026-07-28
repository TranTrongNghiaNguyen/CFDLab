"""
Tests for GeometryRepair.
"""

from __future__ import annotations

import numpy as np
import pytest

from cfdlab.geometry.repair import GeometryRepair

# ==========================================================
# Helper Functions
# ==========================================================


def create_line():
    """
    Unit line.
    """

    return np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )


def create_closed_airfoil():
    """
    Closed trailing-edge airfoil.
    """

    return np.array(
        [
            [1.0, 0.0],
            [0.0, 0.10],
            [1.0, 0.0],
        ]
    )


def create_open_airfoil():
    """
    Open trailing-edge airfoil.
    """

    return np.array(
        [
            [1.0, 0.01],
            [0.0, 0.10],
            [1.0, -0.01],
        ]
    )


def create_duplicate_points():
    """
    Geometry with consecutive duplicate points.
    """

    return np.array(
        [
            [0.0, 0.0],
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )


def create_normalized_line():
    """
    Line requiring normalization.
    """

    return np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )


# ==========================================================
# Sprint 1 - Happy Path Tests
# ==========================================================


def test_normalize_first_point():
    """
    Leading edge moves to x = 0.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )

    repaired = GeometryRepair.normalize(
        coords,
    )

    assert repaired[0, 0] == pytest.approx(
        0.0,
    )


def test_normalize_last_point():
    """
    Trailing edge moves to x = 1.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )

    repaired = GeometryRepair.normalize(
        coords,
    )

    assert repaired[-1, 0] == pytest.approx(
        1.0,
    )


def test_normalize_returns_new_array():
    """
    Normalize returns new array.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )

    repaired = GeometryRepair.normalize(
        coords,
    )

    assert repaired is not coords


def test_remove_duplicate_points():
    """
    Remove consecutive duplicates.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    repaired = GeometryRepair.remove_duplicate_points(
        coords,
    )

    assert (
        len(
            repaired,
        )
        == 2
    )


def test_remove_duplicate_preserves_endpoints():
    """
    First and last points are preserved.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    repaired = GeometryRepair.remove_duplicate_points(
        coords,
    )

    assert np.array_equal(
        repaired[0],
        [0.0, 0.0],
    )

    assert np.array_equal(
        repaired[-1],
        [1.0, 0.0],
    )


def test_repair_orientation_valid():
    """
    Already-valid orientation remains valid.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    repaired = GeometryRepair.repair_orientation(
        coords,
    )

    assert np.array_equal(
        repaired,
        coords,
    )


def test_close_trailing_edge():
    """
    Close trailing edge.
    """

    coords = np.array(
        [
            [1.0, 0.01],
            [0.0, 0.10],
            [1.0, -0.01],
        ]
    )

    repaired = GeometryRepair.close_trailing_edge(
        coords,
    )

    assert repaired[0, 1] == pytest.approx(
        repaired[-1, 1],
    )


def test_open_trailing_edge():
    """
    Open trailing edge.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.10],
            [1.0, 0.0],
        ]
    )

    repaired = GeometryRepair.open_trailing_edge(
        coords,
        gap=0.02,
    )

    assert repaired[0, 1] > repaired[-1, 1]


def test_repair_returns_ndarray():
    """
    Repair returns ndarray.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    repaired = GeometryRepair.repair(
        coords,
    )

    assert isinstance(
        repaired,
        np.ndarray,
    )


def test_repair_shape():
    """
    Repair preserves two columns.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    repaired = GeometryRepair.repair(
        coords,
    )

    assert repaired.shape[1] == 2


# ==========================================================
# Sprint 2 - Invalid Input Tests
# ==========================================================


def test_normalize_invalid_shape():
    """
    Invalid coordinate shape.
    """

    coords = np.array(
        [
            1.0,
            2.0,
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryRepair.normalize(
            coords,
        )


def test_remove_duplicate_invalid_shape():
    """
    Invalid coordinate shape.
    """

    coords = np.array(
        [
            1.0,
            2.0,
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryRepair.remove_duplicate_points(
            coords,
        )


def test_repair_orientation_invalid_shape():
    """
    Invalid coordinate shape.
    """

    coords = np.array(
        [
            1.0,
            2.0,
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryRepair.repair_orientation(
            coords,
        )


def test_close_trailing_edge_invalid_shape():
    """
    Invalid coordinate shape.
    """

    coords = np.array(
        [
            1.0,
            2.0,
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryRepair.close_trailing_edge(
            coords,
        )


def test_open_trailing_edge_invalid_shape():
    """
    Invalid coordinate shape.
    """

    coords = np.array(
        [
            1.0,
            2.0,
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryRepair.open_trailing_edge(
            coords,
            gap=0.02,
        )


def test_repair_invalid_shape():
    """
    Invalid coordinate shape.
    """

    coords = np.array(
        [
            1.0,
            2.0,
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryRepair.repair(
            coords,
        )


def test_remove_duplicate_without_duplicates():
    """
    Geometry without duplicates is unchanged.
    """

    coords = create_closed_airfoil()

    repaired = GeometryRepair.remove_duplicate_points(
        coords,
    )

    assert np.array_equal(
        repaired,
        coords,
    )


def test_close_trailing_edge_already_closed():
    """
    Closed trailing edge remains closed.
    """

    coords = create_closed_airfoil()

    repaired = GeometryRepair.close_trailing_edge(
        coords,
    )

    assert repaired[0, 1] == pytest.approx(
        repaired[-1, 1],
    )


def test_open_trailing_edge_positive_gap():
    """
    Gap becomes positive.
    """

    coords = create_closed_airfoil()

    repaired = GeometryRepair.open_trailing_edge(
        coords,
        gap=0.02,
    )

    assert (repaired[0, 1] - repaired[-1, 1]) > 0.0


def test_repair_returns_new_array():
    """
    Repair returns new object.
    """

    coords = create_closed_airfoil()

    repaired = GeometryRepair.repair(
        coords,
    )

    assert repaired is not coords


# ==========================================================
# Sprint 3 - Property Tests
# ==========================================================


def test_normalize_preserves_input():
    """
    Normalize does not modify input.
    """

    coords = create_normalized_line()

    original = coords.copy()

    GeometryRepair.normalize(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_remove_duplicate_preserves_input():
    """
    Duplicate removal does not modify input.
    """

    coords = create_duplicate_points()

    original = coords.copy()

    GeometryRepair.remove_duplicate_points(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_repair_orientation_preserves_input():
    """
    Orientation repair does not modify input.
    """

    coords = create_closed_airfoil()

    original = coords.copy()

    GeometryRepair.repair_orientation(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_close_trailing_edge_preserves_input():
    """
    Closing TE does not modify input.
    """

    coords = create_open_airfoil()

    original = coords.copy()

    GeometryRepair.close_trailing_edge(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_open_trailing_edge_preserves_input():
    """
    Opening TE does not modify input.
    """

    coords = create_closed_airfoil()

    original = coords.copy()

    GeometryRepair.open_trailing_edge(
        coords,
        gap=0.02,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_repair_preserves_input():
    """
    Repair does not modify input.
    """

    coords = create_duplicate_points()

    original = coords.copy()

    GeometryRepair.repair(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_normalize_repeatability():
    """
    Normalize is repeatable.
    """

    coords = create_normalized_line()

    repaired1 = GeometryRepair.normalize(
        coords,
    )

    repaired2 = GeometryRepair.normalize(
        coords,
    )

    assert np.array_equal(
        repaired1,
        repaired2,
    )


def test_remove_duplicate_repeatability():
    """
    Duplicate removal is repeatable.
    """

    coords = create_duplicate_points()

    repaired1 = GeometryRepair.remove_duplicate_points(
        coords,
    )

    repaired2 = GeometryRepair.remove_duplicate_points(
        coords,
    )

    assert np.array_equal(
        repaired1,
        repaired2,
    )


def test_repair_repeatability():
    """
    Repair is repeatable.
    """

    coords = create_duplicate_points()

    repaired1 = GeometryRepair.repair(
        coords,
    )

    repaired2 = GeometryRepair.repair(
        coords,
    )

    assert np.array_equal(
        repaired1,
        repaired2,
    )


def test_repair_returns_new_object():
    """
    Repair returns different object.
    """

    coords = create_duplicate_points()

    repaired = GeometryRepair.repair(
        coords,
    )

    assert repaired is not coords


# ==========================================================
# Sprint 4 - Regression & Consistency Tests
# ==========================================================


def test_normalize_returns_ndarray():
    """
    Normalize returns ndarray.
    """

    repaired = GeometryRepair.normalize(
        create_normalized_line(),
    )

    assert isinstance(
        repaired,
        np.ndarray,
    )


def test_remove_duplicate_returns_ndarray():
    """
    Duplicate removal returns ndarray.
    """

    repaired = GeometryRepair.remove_duplicate_points(
        create_duplicate_points(),
    )

    assert isinstance(
        repaired,
        np.ndarray,
    )


def test_repair_orientation_returns_ndarray():
    """
    Orientation repair returns ndarray.
    """

    repaired = GeometryRepair.repair_orientation(
        create_closed_airfoil(),
    )

    assert isinstance(
        repaired,
        np.ndarray,
    )


def test_close_trailing_edge_returns_ndarray():
    """
    Close trailing edge returns ndarray.
    """

    repaired = GeometryRepair.close_trailing_edge(
        create_open_airfoil(),
    )

    assert isinstance(
        repaired,
        np.ndarray,
    )


def test_open_trailing_edge_returns_ndarray():
    """
    Open trailing edge returns ndarray.
    """

    repaired = GeometryRepair.open_trailing_edge(
        create_closed_airfoil(),
        gap=0.02,
    )

    assert isinstance(
        repaired,
        np.ndarray,
    )


def test_normalize_shape():
    """
    Normalize preserves shape.
    """

    coords = create_normalized_line()

    repaired = GeometryRepair.normalize(
        coords,
    )

    assert repaired.shape == coords.shape


def test_close_trailing_edge_shape():
    """
    Close trailing edge preserves shape.
    """

    coords = create_open_airfoil()

    repaired = GeometryRepair.close_trailing_edge(
        coords,
    )

    assert repaired.shape == coords.shape


def test_open_trailing_edge_shape():
    """
    Open trailing edge preserves shape.
    """

    coords = create_closed_airfoil()

    repaired = GeometryRepair.open_trailing_edge(
        coords,
        gap=0.02,
    )

    assert repaired.shape == coords.shape


def test_repair_repeatability_again():
    """
    Repair is deterministic.
    """

    coords = create_duplicate_points()

    assert np.array_equal(
        GeometryRepair.repair(
            coords,
        ),
        GeometryRepair.repair(
            coords,
        ),
    )


def test_repair_dtype_preserved():
    """
    Repair preserves dtype.
    """

    coords = create_duplicate_points().astype(
        np.float64,
    )

    repaired = GeometryRepair.repair(
        coords,
    )

    assert repaired.dtype == coords.dtype
