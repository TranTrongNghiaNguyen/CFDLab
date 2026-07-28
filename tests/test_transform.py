"""
Tests for GeometryTransform.
"""

from __future__ import annotations

import numpy as np
import pytest

from cfdlab.geometry.transform import GeometryTransform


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


def create_square():
    """
    Unit square.
    """

    return np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
            [1.0, 1.0],
            [0.0, 1.0],
        ]
    )


def test_translate_x():
    """
    Translate along x.
    """

    coords = create_line()

    moved = GeometryTransform.translate(
        coords,
        dx=2.0,
    )

    assert moved[0, 0] == pytest.approx(2.0)
    assert moved[1, 0] == pytest.approx(3.0)


def test_translate_y():
    """
    Translate along y.
    """

    coords = create_line()

    moved = GeometryTransform.translate(
        coords,
        dy=5.0,
    )

    assert moved[0, 1] == pytest.approx(5.0)
    assert moved[1, 1] == pytest.approx(5.0)


def test_translate_xy():
    """
    Translate along x and y.
    """

    coords = create_line()

    moved = GeometryTransform.translate(
        coords,
        dx=1.0,
        dy=2.0,
    )

    assert np.allclose(
        moved,
        np.array(
            [
                [1.0, 2.0],
                [2.0, 2.0],
            ]
        ),
    )


def test_translate_returns_new_array():
    """
    Translation returns new array.
    """

    coords = create_line()

    moved = GeometryTransform.translate(
        coords,
        dx=1.0,
    )

    assert moved is not coords


def test_translate_preserves_original():
    """
    Translation does not modify original.
    """

    coords = create_line()

    original = coords.copy()

    GeometryTransform.translate(
        coords,
        dx=3.0,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_translate_zero():
    """
    Zero translation.
    """

    coords = create_line()

    moved = GeometryTransform.translate(
        coords,
    )

    assert np.allclose(
        moved,
        coords,
    )


def test_translate_shape():
    """
    Shape is preserved.
    """

    coords = create_square()

    moved = GeometryTransform.translate(
        coords,
        dx=1.0,
    )

    assert moved.shape == coords.shape


def test_translate_dtype():
    """
    Dtype is preserved.
    """

    coords = create_line().astype(
        np.float32,
    )

    moved = GeometryTransform.translate(
        coords,
        dx=1.0,
    )

    assert moved.dtype == coords.dtype


def test_translate_returns_ndarray():
    """
    Translation returns ndarray.
    """

    coords = create_line()

    moved = GeometryTransform.translate(
        coords,
    )

    assert isinstance(
        moved,
        np.ndarray,
    )


def test_translate_negative():
    """
    Negative translation.
    """

    coords = create_line()

    moved = GeometryTransform.translate(
        coords,
        dx=-2.0,
    )

    assert moved[0, 0] == pytest.approx(-2.0)
    assert moved[1, 0] == pytest.approx(-1.0)


def test_scale_x():
    """
    Scale along x.
    """

    coords = create_line()

    scaled = GeometryTransform.scale(
        coords,
        sx=2.0,
    )

    assert scaled[1, 0] == pytest.approx(2.0)


def test_scale_y():
    """
    Scale along y.
    """

    coords = np.array(
        [
            [0.0, 1.0],
            [0.0, 2.0],
        ]
    )

    scaled = GeometryTransform.scale(
        coords,
        sy=3.0,
    )

    assert scaled[0, 1] == pytest.approx(3.0)
    assert scaled[1, 1] == pytest.approx(6.0)


def test_scale_uniform():
    """
    Uniform scaling.
    """

    coords = create_square()

    scaled = GeometryTransform.scale(
        coords,
        sx=2.0,
        sy=2.0,
    )

    assert scaled[1, 0] == pytest.approx(2.0)
    assert scaled[2, 1] == pytest.approx(2.0)


def test_scale_returns_new_array():
    """
    Scale returns new array.
    """

    coords = create_line()

    scaled = GeometryTransform.scale(
        coords,
        sx=2.0,
    )

    assert scaled is not coords


def test_scale_preserves_original():
    """
    Scale does not modify original.
    """

    coords = create_line()

    original = coords.copy()

    GeometryTransform.scale(
        coords,
        sx=3.0,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_scale_identity():
    """
    Identity scaling.
    """

    coords = create_square()

    scaled = GeometryTransform.scale(
        coords,
    )

    assert np.allclose(
        scaled,
        coords,
    )


def test_scale_shape():
    """
    Shape is preserved.
    """

    coords = create_square()

    scaled = GeometryTransform.scale(
        coords,
        sx=2.0,
    )

    assert scaled.shape == coords.shape


def test_scale_dtype():
    """
    Dtype is preserved.
    """

    coords = create_square().astype(
        np.float32,
    )

    scaled = GeometryTransform.scale(
        coords,
        sx=2.0,
    )

    assert scaled.dtype == coords.dtype


def test_scale_returns_ndarray():
    """
    Scale returns ndarray.
    """

    coords = create_square()

    scaled = GeometryTransform.scale(
        coords,
    )

    assert isinstance(
        scaled,
        np.ndarray,
    )


def test_scale_about_center():
    """
    Scale about a custom center.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [2.0, 0.0],
        ]
    )

    scaled = GeometryTransform.scale(
        coords,
        sx=2.0,
        center=(1.0, 0.0),
    )

    assert scaled[0, 0] == pytest.approx(1.0)
    assert scaled[1, 0] == pytest.approx(3.0)


def test_rotate_90():
    """
    Rotate 90 degrees.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [2.0, 0.0],
        ]
    )

    rotated = GeometryTransform.rotate(
        coords,
        angle=90.0,
    )

    assert rotated[0, 0] == pytest.approx(
        0.0,
        abs=1e-12,
    )

    assert rotated[0, 1] == pytest.approx(
        1.0,
        abs=1e-12,
    )


def test_rotate_180():
    """
    Rotate 180 degrees.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [2.0, 0.0],
        ]
    )

    rotated = GeometryTransform.rotate(
        coords,
        angle=180.0,
    )

    assert rotated[0, 0] == pytest.approx(
        -1.0,
        abs=1e-12,
    )

    assert rotated[0, 1] == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_rotate_360():
    """
    Rotate 360 degrees.
    """

    coords = create_square()

    rotated = GeometryTransform.rotate(
        coords,
        angle=360.0,
    )

    assert np.allclose(
        rotated,
        coords,
        atol=1e-12,
    )


def test_rotate_minus_90():
    """
    Rotate -90 degrees.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [2.0, 0.0],
        ]
    )

    rotated = GeometryTransform.rotate(
        coords,
        angle=-90.0,
    )

    assert rotated[0, 0] == pytest.approx(
        0.0,
        abs=1e-12,
    )

    assert rotated[0, 1] == pytest.approx(
        -1.0,
        abs=1e-12,
    )


def test_rotate_returns_new_array():
    """
    Rotation returns new array.
    """

    coords = create_square()

    rotated = GeometryTransform.rotate(
        coords,
        angle=45.0,
    )

    assert rotated is not coords


def test_rotate_preserves_original():
    """
    Rotation does not modify original.
    """

    coords = create_square()

    original = coords.copy()

    GeometryTransform.rotate(
        coords,
        angle=45.0,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_rotate_shape():
    """
    Shape is preserved.
    """

    coords = create_square()

    rotated = GeometryTransform.rotate(
        coords,
        angle=60.0,
    )

    assert rotated.shape == coords.shape


def test_rotate_dtype():
    """
    Dtype is preserved.
    """

    coords = create_square().astype(
        np.float32,
    )

    rotated = GeometryTransform.rotate(
        coords,
        angle=45.0,
    )

    assert rotated.dtype == coords.dtype


def test_rotate_returns_ndarray():
    """
    Rotation returns ndarray.
    """

    coords = create_square()

    rotated = GeometryTransform.rotate(
        coords,
        angle=30.0,
    )

    assert isinstance(
        rotated,
        np.ndarray,
    )


def test_rotate_about_center():
    """
    Rotate about custom center.
    """

    coords = np.array(
        [
            [2.0, 0.0],
            [3.0, 0.0],
        ]
    )

    rotated = GeometryTransform.rotate(
        coords,
        angle=180.0,
        center=(1.0, 0.0),
    )

    assert rotated[0, 0] == pytest.approx(
        0.0,
        abs=1e-12,
    )

    assert rotated[0, 1] == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_mirror_x():
    """
    Mirror about x-axis.
    """

    coords = np.array(
        [
            [0.0, 1.0],
            [1.0, 2.0],
        ]
    )

    mirrored = GeometryTransform.mirror_x(
        coords,
    )

    assert mirrored[0, 1] == pytest.approx(-1.0)
    assert mirrored[1, 1] == pytest.approx(-2.0)


def test_mirror_y():
    """
    Mirror about y-axis.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [2.0, 1.0],
        ]
    )

    mirrored = GeometryTransform.mirror_y(
        coords,
    )

    assert mirrored[0, 0] == pytest.approx(-1.0)
    assert mirrored[1, 0] == pytest.approx(-2.0)


def test_mirror_x_twice():
    """
    Mirror twice about x-axis.
    """

    coords = create_square()

    mirrored = GeometryTransform.mirror_x(coords)
    mirrored = GeometryTransform.mirror_x(mirrored)

    assert np.allclose(
        mirrored,
        coords,
    )


def test_mirror_y_twice():
    """
    Mirror twice about y-axis.
    """

    coords = create_square()

    mirrored = GeometryTransform.mirror_y(coords)
    mirrored = GeometryTransform.mirror_y(mirrored)

    assert np.allclose(
        mirrored,
        coords,
    )


def test_mirror_x_returns_new_array():
    """
    Mirror x returns new array.
    """

    coords = create_square()

    mirrored = GeometryTransform.mirror_x(coords)

    assert mirrored is not coords


def test_mirror_y_returns_new_array():
    """
    Mirror y returns new array.
    """

    coords = create_square()

    mirrored = GeometryTransform.mirror_y(coords)

    assert mirrored is not coords


def test_mirror_preserves_original():
    """
    Mirror does not modify original.
    """

    coords = create_square()

    original = coords.copy()

    GeometryTransform.mirror_x(coords)

    assert np.array_equal(
        coords,
        original,
    )


def test_mirror_shape():
    """
    Shape is preserved.
    """

    coords = create_square()

    mirrored = GeometryTransform.mirror_y(coords)

    assert mirrored.shape == coords.shape


def test_mirror_dtype():
    """
    Dtype is preserved.
    """

    coords = create_square().astype(
        np.float32,
    )

    mirrored = GeometryTransform.mirror_x(coords)

    assert mirrored.dtype == coords.dtype


def test_mirror_returns_ndarray():
    """
    Mirror returns ndarray.
    """

    coords = create_square()

    mirrored = GeometryTransform.mirror_x(coords)

    assert isinstance(
        mirrored,
        np.ndarray,
    )
