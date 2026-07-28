"""
Tests for GeometryInterpolation.
"""

from __future__ import annotations

import numpy as np
import pytest

from cfdlab.geometry.interpolation import GeometryInterpolation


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


def create_polyline():
    """
    Polyline.
    """

    return np.array(
        [
            [0.0, 0.0],
            [0.5, 0.5],
            [1.0, 0.0],
        ]
    )


def test_uniform_spacing_size():
    """
    Correct number of points.
    """

    x = GeometryInterpolation.uniform_spacing(
        10,
    )

    assert len(x) == 10


def test_uniform_spacing_first():
    """
    First point is zero.
    """

    x = GeometryInterpolation.uniform_spacing(
        20,
    )

    assert x[0] == pytest.approx(
        0.0,
    )


def test_uniform_spacing_last():
    """
    Last point is one.
    """

    x = GeometryInterpolation.uniform_spacing(
        20,
    )

    assert x[-1] == pytest.approx(
        1.0,
    )


def test_uniform_spacing_ndarray():
    """
    Return ndarray.
    """

    x = GeometryInterpolation.uniform_spacing(
        20,
    )

    assert isinstance(
        x,
        np.ndarray,
    )


def test_uniform_spacing_dtype():
    """
    Floating dtype.
    """

    x = GeometryInterpolation.uniform_spacing(
        10,
    )

    assert np.issubdtype(
        x.dtype,
        np.floating,
    )


def test_uniform_spacing_monotonic():
    """
    Coordinates are increasing.
    """

    x = GeometryInterpolation.uniform_spacing(
        100,
    )

    assert np.all(np.diff(x) > 0.0)


def test_uniform_spacing_equal_step():
    """
    Constant spacing.
    """

    x = GeometryInterpolation.uniform_spacing(
        21,
    )

    dx = np.diff(x)

    assert np.allclose(
        dx,
        dx[0],
    )


def test_uniform_spacing_invalid():
    """
    Invalid point count.
    """

    with pytest.raises(
        ValueError,
    ):
        GeometryInterpolation.uniform_spacing(
            1,
        )


def test_uniform_spacing_shape():
    """
    One-dimensional output.
    """

    x = GeometryInterpolation.uniform_spacing(
        50,
    )

    assert x.ndim == 1


def test_uniform_spacing_returns_new():
    """
    Independent arrays.
    """

    x1 = GeometryInterpolation.uniform_spacing(
        20,
    )

    x2 = GeometryInterpolation.uniform_spacing(
        20,
    )

    assert x1 is not x2


def test_cosine_spacing_size():
    """
    Correct number of points.
    """

    x = GeometryInterpolation.cosine_spacing(
        20,
    )

    assert len(x) == 20


def test_cosine_spacing_first():
    """
    First point is zero.
    """

    x = GeometryInterpolation.cosine_spacing(
        20,
    )

    assert x[0] == pytest.approx(
        0.0,
    )


def test_cosine_spacing_last():
    """
    Last point is one.
    """

    x = GeometryInterpolation.cosine_spacing(
        20,
    )

    assert x[-1] == pytest.approx(
        1.0,
    )


def test_cosine_spacing_ndarray():
    """
    Return ndarray.
    """

    x = GeometryInterpolation.cosine_spacing(
        30,
    )

    assert isinstance(
        x,
        np.ndarray,
    )


def test_cosine_spacing_dtype():
    """
    Floating dtype.
    """

    x = GeometryInterpolation.cosine_spacing(
        20,
    )

    assert np.issubdtype(
        x.dtype,
        np.floating,
    )


def test_cosine_spacing_monotonic():
    """
    Coordinates are increasing.
    """

    x = GeometryInterpolation.cosine_spacing(
        100,
    )

    assert np.all(np.diff(x) > 0.0)


def test_cosine_spacing_invalid():
    """
    Invalid point count.
    """

    with pytest.raises(
        ValueError,
    ):
        GeometryInterpolation.cosine_spacing(
            1,
        )


def test_cosine_spacing_shape():
    """
    One-dimensional output.
    """

    x = GeometryInterpolation.cosine_spacing(
        40,
    )

    assert x.ndim == 1


def test_cosine_spacing_cluster_near_edges():
    """
    Cosine spacing clusters points near edges.
    """

    x = GeometryInterpolation.cosine_spacing(
        101,
    )

    first = x[1] - x[0]
    middle = x[51] - x[50]

    assert first < middle


def test_cosine_spacing_returns_new():
    """
    Independent arrays.
    """

    x1 = GeometryInterpolation.cosine_spacing(
        20,
    )

    x2 = GeometryInterpolation.cosine_spacing(
        20,
    )

    assert x1 is not x2


def test_interpolate_surface_size():
    """
    Output size matches x_new.
    """

    x = np.array([0.0, 1.0])
    y = np.array([0.0, 2.0])

    x_new = np.linspace(
        0.0,
        1.0,
        21,
    )

    y_new = GeometryInterpolation.interpolate_surface(
        x,
        y,
        x_new,
    )

    assert len(y_new) == len(x_new)


def test_interpolate_surface_first():
    """
    Preserve first value.
    """

    x = np.array([0.0, 1.0])
    y = np.array([0.0, 2.0])

    x_new = np.linspace(
        0.0,
        1.0,
        11,
    )

    y_new = GeometryInterpolation.interpolate_surface(
        x,
        y,
        x_new,
    )

    assert y_new[0] == pytest.approx(
        0.0,
    )


def test_interpolate_surface_last():
    """
    Preserve last value.
    """

    x = np.array([0.0, 1.0])
    y = np.array([0.0, 2.0])

    x_new = np.linspace(
        0.0,
        1.0,
        11,
    )

    y_new = GeometryInterpolation.interpolate_surface(
        x,
        y,
        x_new,
    )

    assert y_new[-1] == pytest.approx(
        2.0,
    )


def test_interpolate_surface_linear():
    """
    Linear interpolation.
    """

    x = np.array([0.0, 1.0])
    y = np.array([0.0, 2.0])

    x_new = np.array(
        [
            0.0,
            0.5,
            1.0,
        ]
    )

    y_new = GeometryInterpolation.interpolate_surface(
        x,
        y,
        x_new,
    )

    assert np.allclose(
        y_new,
        [
            0.0,
            1.0,
            2.0,
        ],
    )


def test_interpolate_surface_unsorted_x():
    """
    Unsorted x is supported.
    """

    x = np.array(
        [
            1.0,
            0.0,
        ]
    )

    y = np.array(
        [
            2.0,
            0.0,
        ]
    )

    x_new = np.array(
        [
            0.5,
        ]
    )

    y_new = GeometryInterpolation.interpolate_surface(
        x,
        y,
        x_new,
    )

    assert y_new[0] == pytest.approx(
        1.0,
    )


def test_interpolate_surface_returns_ndarray():
    """
    Return ndarray.
    """

    x = np.array([0.0, 1.0])
    y = np.array([0.0, 1.0])

    x_new = np.linspace(
        0.0,
        1.0,
        10,
    )

    y_new = GeometryInterpolation.interpolate_surface(
        x,
        y,
        x_new,
    )

    assert isinstance(
        y_new,
        np.ndarray,
    )


def test_interpolate_surface_dtype():
    """
    Preserve floating dtype.
    """

    x = np.array(
        [0.0, 1.0],
        dtype=np.float64,
    )

    y = np.array(
        [0.0, 2.0],
        dtype=np.float64,
    )

    x_new = np.linspace(
        0.0,
        1.0,
        5,
    )

    y_new = GeometryInterpolation.interpolate_surface(
        x,
        y,
        x_new,
    )

    assert np.issubdtype(
        y_new.dtype,
        np.floating,
    )


def test_interpolate_surface_preserves_inputs():
    """
    Inputs are unchanged.
    """

    x = np.array([0.0, 1.0])
    y = np.array([0.0, 2.0])

    x0 = x.copy()
    y0 = y.copy()

    GeometryInterpolation.interpolate_surface(
        x,
        y,
        np.linspace(
            0.0,
            1.0,
            10,
        ),
    )

    assert np.array_equal(
        x,
        x0,
    )

    assert np.array_equal(
        y,
        y0,
    )


def test_interpolate_surface_invalid_length():
    """
    x and y must have same length.
    """

    with pytest.raises(
        ValueError,
    ):
        GeometryInterpolation.interpolate_surface(
            np.array([0.0, 1.0]),
            np.array([0.0]),
            np.array([0.5]),
        )


def test_interpolate_surface_output_shape():
    """
    Output shape.
    """

    x = np.array([0.0, 1.0])
    y = np.array([0.0, 2.0])

    x_new = np.linspace(
        0.0,
        1.0,
        30,
    )

    y_new = GeometryInterpolation.interpolate_surface(
        x,
        y,
        x_new,
    )

    assert y_new.shape == (30,)


def test_resample_size():
    """
    Output point count.
    """

    coords = create_polyline()

    new = GeometryInterpolation.resample(
        coords,
        n_points=25,
    )

    assert len(new) == 25


def test_resample_first_point():
    """
    Preserve first point.
    """

    coords = create_polyline()

    new = GeometryInterpolation.resample(
        coords,
        n_points=20,
    )

    assert np.allclose(
        new[0],
        coords[0],
    )


def test_resample_last_point():
    """
    Preserve last point.
    """

    coords = create_polyline()

    new = GeometryInterpolation.resample(
        coords,
        n_points=20,
    )

    assert np.allclose(
        new[-1],
        coords[-1],
    )


def test_resample_uniform_spacing():
    """
    Uniform spacing.
    """

    coords = create_polyline()

    new = GeometryInterpolation.resample(
        coords,
        n_points=20,
        spacing="uniform",
    )

    assert len(new) == 20


def test_resample_cosine_spacing():
    """
    Cosine spacing.
    """

    coords = create_polyline()

    new = GeometryInterpolation.resample(
        coords,
        n_points=20,
        spacing="cosine",
    )

    assert len(new) == 20


def test_resample_returns_ndarray():
    """
    Return ndarray.
    """

    coords = create_polyline()

    new = GeometryInterpolation.resample(
        coords,
    )

    assert isinstance(
        new,
        np.ndarray,
    )


def test_resample_returns_new_array():
    """
    Return new array.
    """

    coords = create_polyline()

    new = GeometryInterpolation.resample(
        coords,
    )

    assert new is not coords


def test_resample_preserves_original():
    """
    Original array unchanged.
    """

    coords = create_polyline()

    original = coords.copy()

    GeometryInterpolation.resample(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_resample_invalid_spacing():
    """
    Invalid spacing.
    """

    coords = create_polyline()

    with pytest.raises(
        ValueError,
    ):
        GeometryInterpolation.resample(
            coords,
            spacing="invalid",
        )


def test_resample_shape():
    """
    Output shape.
    """

    coords = create_polyline()

    new = GeometryInterpolation.resample(
        coords,
        n_points=40,
    )

    assert new.shape == (
        40,
        2,
    )


def test_resample_airfoil_size():
    """
    Upper/lower point count.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    xu, yu2, xl, yl2 = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
        n_points=25,
    )

    assert len(xu) == 25
    assert len(xl) == 25


def test_resample_airfoil_upper_first():
    """
    Preserve upper leading edge.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    xu, yu2, _, _ = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
    )

    assert xu[0] == pytest.approx(0.0)
    assert yu2[0] == pytest.approx(0.1)


def test_resample_airfoil_lower_first():
    """
    Preserve lower leading edge.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    _, _, xl, yl2 = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
    )

    assert xl[0] == pytest.approx(0.0)
    assert yl2[0] == pytest.approx(-0.1)


def test_resample_airfoil_shape():
    """
    Output arrays have equal size.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    xu, yu2, xl, yl2 = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
        n_points=40,
    )

    assert len(xu) == len(yu2)
    assert len(xl) == len(yl2)


def test_resample_airfoil_returns_tuple():
    """
    Return tuple.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    result = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
    )

    assert isinstance(result, tuple)


def test_resample_airfoil_four_arrays():
    """
    Four arrays returned.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    result = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
    )

    assert len(result) == 4


def test_resample_airfoil_preserves_input():
    """
    Inputs unchanged.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    x0 = x.copy()

    GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
    )

    assert np.array_equal(
        x,
        x0,
    )


def test_resample_airfoil_uniform():
    """
    Uniform spacing.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    xu, _, _, _ = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
        spacing="uniform",
    )

    assert len(xu) == 200


def test_resample_airfoil_cosine():
    """
    Cosine spacing.
    """

    x = np.array([0.0, 1.0])
    yu = np.array([0.1, 0.0])
    yl = np.array([-0.1, 0.0])

    xu, _, _, _ = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
        spacing="cosine",
    )

    assert len(xu) == 200


def test_resample_airfoil_dtype():
    """
    Floating dtype.
    """

    x = np.array([0.0, 1.0])

    yu = np.array(
        [0.1, 0.0],
        dtype=np.float64,
    )

    yl = np.array(
        [-0.1, 0.0],
        dtype=np.float64,
    )

    xu, _, _, _ = GeometryInterpolation.resample_airfoil(
        x,
        yu,
        x,
        yl,
    )

    assert np.issubdtype(
        xu.dtype,
        np.floating,
    )
