"""
Tests for GeometryAnalyzer.
"""

from __future__ import annotations

import numpy as np
import pytest

from cfdlab.geometry.analyzer import GeometryAnalyzer


def create_line():
    """
    Create a unit line.
    """

    return np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )


def create_square():
    """
    Create a unit square.
    """

    return np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
            [1.0, 1.0],
            [0.0, 1.0],
            [0.0, 0.0],
        ]
    )


def test_chord():
    """
    Test chord length.
    """

    coords = create_line()

    chord = GeometryAnalyzer.chord(
        coords,
    )

    assert chord == pytest.approx(
        1.0,
    )


def test_arc_length():
    """
    Test arc length.
    """

    coords = create_line()

    length = GeometryAnalyzer.arc_length(
        coords,
    )

    assert length == pytest.approx(
        1.0,
    )


def test_arc_length_square():
    """
    Test square perimeter.
    """

    coords = create_square()

    length = GeometryAnalyzer.arc_length(
        coords,
    )

    assert length == pytest.approx(
        4.0,
    )


def test_bounding_box():
    """
    Test bounding box.
    """

    coords = create_square()

    xmin, xmax, ymin, ymax = GeometryAnalyzer.bounding_box(
        coords,
    )

    assert xmin == 0.0
    assert xmax == 1.0
    assert ymin == 0.0
    assert ymax == 1.0


def test_centroid():
    """
    Test centroid.
    """

    coords = create_square()

    x, y = GeometryAnalyzer.centroid(
        coords,
    )

    assert x == pytest.approx(
        0.4,
    )

    assert y == pytest.approx(
        0.4,
    )


def test_area():
    """
    Test polygon area.
    """

    coords = create_square()

    area = GeometryAnalyzer.area(
        coords,
    )

    assert area == pytest.approx(
        1.0,
    )


def test_normalize():
    """
    Test normalization.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )

    normalized = GeometryAnalyzer.normalize(
        coords,
    )

    chord = GeometryAnalyzer.chord(
        normalized,
    )

    assert chord == pytest.approx(
        1.0,
    )


def test_merge_surfaces():
    """
    Test merge surfaces.
    """

    upper = np.array(
        [
            [0.0, 1.0],
            [1.0, 1.0],
        ]
    )

    lower = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    coords = GeometryAnalyzer.merge_surfaces(
        upper,
        lower,
    )

    assert len(coords) == 3


def test_split_surfaces():
    """
    Test split surfaces.
    """

    upper = np.array(
        [
            [0.0, 1.0],
            [1.0, 1.0],
        ]
    )

    lower = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    coords = GeometryAnalyzer.merge_surfaces(
        upper,
        lower,
    )

    upper2, lower2 = GeometryAnalyzer.split_surfaces(
        coords,
    )

    assert len(upper2) == 2
    assert len(lower2) == 2


def test_check_coords():
    """
    Test coordinate validation.
    """

    coords = create_line()

    GeometryAnalyzer._check_coords(
        coords,
    )


def test_check_coords_invalid_dimension():
    """
    Coordinates must have two columns.
    """

    coords = np.array(
        [
            [0.0],
            [1.0],
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryAnalyzer._check_coords(
            coords,
        )


def test_check_coords_three_columns():
    """
    Three-column coordinates are invalid.
    """

    coords = np.zeros(
        (
            4,
            3,
        )
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryAnalyzer._check_coords(
            coords,
        )


def test_check_coords_single_point():
    """
    A single point is invalid.
    """

    coords = np.array(
        [
            [0.0, 0.0],
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryAnalyzer._check_coords(
            coords,
        )


def test_check_coords_float32():
    """
    Float32 coordinates are accepted.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ],
        dtype=np.float32,
    )

    GeometryAnalyzer._check_coords(
        coords,
    )


def test_check_coords_integer():
    """
    Integer coordinates are accepted.
    """

    coords = np.array(
        [
            [0, 0],
            [1, 0],
        ]
    )

    GeometryAnalyzer._check_coords(
        coords,
    )


def test_arc_length_vertical():
    """
    Vertical line length.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [0.0, 3.0],
        ]
    )

    assert GeometryAnalyzer.arc_length(
        coords,
    ) == pytest.approx(
        3.0,
    )


def test_arc_length_diagonal():
    """
    Diagonal line length.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [1.0, 1.0],
        ]
    )

    assert GeometryAnalyzer.arc_length(
        coords,
    ) == pytest.approx(
        np.sqrt(2),
    )


def test_arc_length_duplicate_points():
    """
    Duplicate points do not affect length.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
            [1.0, 0.0],
        ]
    )

    assert GeometryAnalyzer.arc_length(
        coords,
    ) == pytest.approx(
        1.0,
    )


def test_area_triangle():
    """
    Triangle area.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
            [0.0, 1.0],
            [0.0, 0.0],
        ]
    )

    assert GeometryAnalyzer.area(
        coords,
    ) == pytest.approx(
        0.5,
    )


def test_area_clockwise():
    """
    Clockwise polygon.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [0.0, 1.0],
            [1.0, 1.0],
            [1.0, 0.0],
            [0.0, 0.0],
        ]
    )

    assert GeometryAnalyzer.area(
        coords,
    ) == pytest.approx(
        1.0,
    )


def test_normalize_returns_copy():
    """
    Normalize returns a new array.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )

    normalized = GeometryAnalyzer.normalize(
        coords,
    )

    assert normalized is not coords


def test_normalize_preserves_shape():
    """
    Shape is preserved.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )

    normalized = GeometryAnalyzer.normalize(
        coords,
    )

    assert normalized.shape == coords.shape


def test_normalize_unit_chord():
    """
    Chord becomes one.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )

    normalized = GeometryAnalyzer.normalize(
        coords,
    )

    assert GeometryAnalyzer.chord(
        normalized,
    ) == pytest.approx(
        1.0,
    )


def test_normalize_does_not_modify_original():
    """
    Original coordinates remain unchanged.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ]
    )

    original = coords.copy()

    GeometryAnalyzer.normalize(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_normalize_zero_chord():
    """
    Zero chord raises ValueError.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [1.0, 1.0],
        ]
    )

    with pytest.raises(
        ValueError,
    ):
        GeometryAnalyzer.normalize(
            coords,
        )


def test_bounding_box_negative():
    """
    Bounding box with negative coordinates.
    """

    coords = np.array(
        [
            [-2.0, -3.0],
            [1.0, 5.0],
        ]
    )

    xmin, xmax, ymin, ymax = GeometryAnalyzer.bounding_box(
        coords,
    )

    assert xmin == -2.0
    assert xmax == 1.0
    assert ymin == -3.0
    assert ymax == 5.0


def test_bounding_box_vertical():
    """
    Vertical line bounding box.
    """

    coords = np.array(
        [
            [2.0, 1.0],
            [2.0, 5.0],
        ]
    )

    xmin, xmax, ymin, ymax = GeometryAnalyzer.bounding_box(
        coords,
    )

    assert xmin == xmax == 2.0
    assert ymin == 1.0
    assert ymax == 5.0


def test_bounding_box_horizontal():
    """
    Horizontal line bounding box.
    """

    coords = np.array(
        [
            [1.0, 3.0],
            [5.0, 3.0],
        ]
    )

    xmin, xmax, ymin, ymax = GeometryAnalyzer.bounding_box(
        coords,
    )

    assert xmin == 1.0
    assert xmax == 5.0
    assert ymin == ymax == 3.0


def test_merge_split_round_trip():
    """
    Merge then split.
    """

    upper = np.array(
        [
            [0.0, 1.0],
            [1.0, 1.0],
        ]
    )

    lower = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    merged = GeometryAnalyzer.merge_surfaces(
        upper,
        lower,
    )

    upper2, lower2 = GeometryAnalyzer.split_surfaces(
        merged,
    )

    assert len(
        upper2,
    ) == len(
        upper,
    )

    assert len(
        lower2,
    ) == len(
        lower,
    )


def test_merge_preserves_leading_edge():
    """
    Leading edge exists after merge.
    """

    upper = np.array(
        [
            [0.0, 1.0],
            [1.0, 1.0],
        ]
    )

    lower = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    merged = GeometryAnalyzer.merge_surfaces(
        upper,
        lower,
    )

    assert np.any(
        merged[:, 0] == 0.0,
    )


def test_centroid_triangle():
    """
    Triangle centroid.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [2.0, 0.0],
            [0.0, 2.0],
        ]
    )

    x, y = GeometryAnalyzer.centroid(
        coords,
    )

    assert x == pytest.approx(
        2.0 / 3.0,
    )

    assert y == pytest.approx(
        2.0 / 3.0,
    )


def test_centroid_negative():
    """
    Negative coordinates.
    """

    coords = np.array(
        [
            [-1.0, -1.0],
            [1.0, -1.0],
            [1.0, 1.0],
            [-1.0, 1.0],
        ]
    )

    x, y = GeometryAnalyzer.centroid(
        coords,
    )

    assert x == pytest.approx(0.0)
    assert y == pytest.approx(0.0)


def test_area_negative_coordinates():
    """
    Area with negative coordinates.
    """

    coords = np.array(
        [
            [-1.0, -1.0],
            [1.0, -1.0],
            [1.0, 1.0],
            [-1.0, 1.0],
            [-1.0, -1.0],
        ]
    )

    assert GeometryAnalyzer.area(
        coords,
    ) == pytest.approx(
        4.0,
    )


def test_area_returns_float():
    """
    Area returns float.
    """

    area = GeometryAnalyzer.area(
        create_square(),
    )

    assert isinstance(
        area,
        float,
    )


def test_normalize_returns_ndarray():
    """
    Normalize returns ndarray.
    """

    coords = create_line()

    normalized = GeometryAnalyzer.normalize(
        coords,
    )

    assert isinstance(
        normalized,
        np.ndarray,
    )


def test_normalize_dtype():
    """
    Dtype is preserved.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [4.0, 0.0],
        ],
        dtype=np.float64,
    )

    normalized = GeometryAnalyzer.normalize(
        coords,
    )

    assert normalized.dtype == coords.dtype


def test_arc_length_returns_float():
    """
    Arc length returns float.
    """

    length = GeometryAnalyzer.arc_length(
        create_line(),
    )

    assert isinstance(
        length,
        float,
    )


def test_bounding_box_returns_tuple():
    """
    Bounding box returns tuple.
    """

    bbox = GeometryAnalyzer.bounding_box(
        create_square(),
    )

    assert isinstance(
        bbox,
        tuple,
    )

    assert (
        len(
            bbox,
        )
        == 4
    )


def test_merge_returns_ndarray():
    """
    Merge returns ndarray.
    """

    upper = np.array(
        [
            [0.0, 1.0],
            [1.0, 1.0],
        ]
    )

    lower = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    merged = GeometryAnalyzer.merge_surfaces(
        upper,
        lower,
    )

    assert isinstance(
        merged,
        np.ndarray,
    )


def test_split_returns_tuple():
    """
    Split returns tuple.
    """

    upper = np.array(
        [
            [0.0, 1.0],
            [1.0, 1.0],
        ]
    )

    lower = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    merged = GeometryAnalyzer.merge_surfaces(
        upper,
        lower,
    )

    result = GeometryAnalyzer.split_surfaces(
        merged,
    )

    assert isinstance(
        result,
        tuple,
    )

    assert (
        len(
            result,
        )
        == 2
    )
