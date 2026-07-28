"""
Tests for GeometryValidation.
"""

from __future__ import annotations

import numpy as np
import pytest

from cfdlab.geometry.validation import GeometryValidation, ValidationReport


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
    Closed trailing edge.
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
    Open trailing edge.
    """

    return np.array(
        [
            [1.0, 0.01],
            [0.0, 0.10],
            [1.0, -0.01],
        ]
    )


def test_duplicate_points_valid():
    """
    No duplicate points.
    """

    coords = create_line()

    assert (
        GeometryValidation.check_duplicate_points(
            coords,
        )
        is True
    )


def test_orientation_valid():
    """
    TE-LE-TE orientation.
    """

    coords = create_closed_airfoil()

    assert (
        GeometryValidation.check_orientation(
            coords,
        )
        is True
    )


def test_trailing_edge_closed():
    """
    Closed trailing edge.
    """

    coords = create_closed_airfoil()

    assert GeometryValidation.check_trailing_edge(
        coords,
        expected="closed",
    )


def test_trailing_edge_open():
    """
    Open trailing edge.
    """

    coords = create_open_airfoil()

    assert GeometryValidation.check_trailing_edge(
        coords,
        expected="open",
    )


def test_trailing_edge_none():
    """
    Skip trailing-edge check.
    """

    coords = create_closed_airfoil()

    assert GeometryValidation.check_trailing_edge(
        coords,
        expected=None,
    )


def test_is_valid():
    """
    Valid geometry.
    """

    coords = create_closed_airfoil()

    assert GeometryValidation.is_valid(
        coords,
    )


def test_validation_report():
    """
    Validation report.
    """

    coords = create_closed_airfoil()

    report = GeometryValidation.validation_report(
        coords,
    )

    assert report.valid is True


def test_validation_report_messages():
    """
    Messages list.
    """

    coords = create_line()

    report = GeometryValidation.validation_report(
        coords,
    )

    assert isinstance(
        report.messages,
        list,
    )


def test_validation_report_repr():
    """
    Repr.
    """

    report = ValidationReport(
        valid=True,
    )

    assert "ValidationReport" in repr(report)


def test_validation_report_valid_flag():
    """
    Valid flag.
    """

    report = ValidationReport(
        valid=True,
    )

    assert report.valid is True


def test_duplicate_points_invalid():
    """
    Duplicate points detected.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [0.0, 0.0],
            [1.0, 0.0],
        ]
    )

    assert (
        GeometryValidation.check_duplicate_points(
            coords,
        )
        is False
    )


def test_orientation_invalid():
    """
    Invalid orientation.
    """

    coords = np.array(
        [
            [0.0, 0.0],
            [1.0, 0.0],
            [0.0, 1.0],
        ]
    )

    assert (
        GeometryValidation.check_orientation(
            coords,
        )
        is False
    )


def test_trailing_edge_invalid_expected():
    """
    Invalid expected argument.
    """

    coords = create_closed_airfoil()

    with pytest.raises(
        ValueError,
    ):
        GeometryValidation.check_trailing_edge(
            coords,
            expected="invalid",
        )


def test_is_valid_duplicate_points():
    """
    Invalid because of duplicates.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    assert (
        GeometryValidation.is_valid(
            coords,
        )
        is False
    )


def test_validation_report_duplicate_points():
    """
    Duplicate flag.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert report.duplicate_points is True


def test_validation_report_invalid():
    """
    Report becomes invalid.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert report.valid is False


def test_validation_report_contains_message():
    """
    Error message exists.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert len(report.messages) > 0


def test_validation_report_duplicate_message():
    """
    Duplicate message.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert "Duplicated points detected." in report.messages


def test_validation_report_correct_orientation_flag():
    """
    Orientation flag stays True.
    """

    coords = create_closed_airfoil()

    report = GeometryValidation.validation_report(
        coords,
    )

    assert report.correct_orientation is True


def test_validation_report_trailing_edge_flag():
    """
    Trailing-edge flag.
    """

    coords = create_closed_airfoil()

    report = GeometryValidation.validation_report(
        coords,
    )

    assert report.trailing_edge_ok is True


def test_is_valid_matches_report():
    """
    is_valid() matches report.valid.
    """

    coords = create_closed_airfoil()

    report = GeometryValidation.validation_report(
        coords,
    )

    assert (
        GeometryValidation.is_valid(
            coords,
        )
        == report.valid
    )


def test_invalid_matches_report():
    """
    Invalid geometry matches report.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert (
        GeometryValidation.is_valid(
            coords,
        )
        == report.valid
    )


def test_validation_report_preserves_input():
    """
    Input array is unchanged.
    """

    coords = create_closed_airfoil()

    original = coords.copy()

    GeometryValidation.validation_report(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_is_valid_preserves_input():
    """
    is_valid() does not modify input.
    """

    coords = create_closed_airfoil()

    original = coords.copy()

    GeometryValidation.is_valid(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_duplicate_check_preserves_input():
    """
    Duplicate check does not modify input.
    """

    coords = create_closed_airfoil()

    original = coords.copy()

    GeometryValidation.check_duplicate_points(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_orientation_check_preserves_input():
    """
    Orientation check does not modify input.
    """

    coords = create_closed_airfoil()

    original = coords.copy()

    GeometryValidation.check_orientation(
        coords,
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_trailing_edge_check_preserves_input():
    """
    Trailing-edge check does not modify input.
    """

    coords = create_closed_airfoil()

    original = coords.copy()

    GeometryValidation.check_trailing_edge(
        coords,
        expected="closed",
    )

    assert np.array_equal(
        coords,
        original,
    )


def test_validation_report_pass_message():
    """
    PASS report contains success message.
    """

    report = GeometryValidation.validation_report(
        create_closed_airfoil(),
    )

    assert "Geometry validation passed." in report.messages


def test_validation_report_fail_has_no_pass_message():
    """
    FAIL report must not contain PASS message.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert "Geometry validation passed." not in report.messages


def test_validation_report_idempotent():
    """
    Multiple calls produce identical reports.
    """

    coords = create_closed_airfoil()

    report1 = GeometryValidation.validation_report(
        coords,
    )

    report2 = GeometryValidation.validation_report(
        coords,
    )

    assert report1 == report2


def test_validation_report_is_dataclass():
    """
    Report is ValidationReport.
    """

    report = GeometryValidation.validation_report(
        create_closed_airfoil(),
    )

    assert isinstance(
        report,
        ValidationReport,
    )


def test_validation_report_messages_type():
    """
    Messages is list.
    """

    report = GeometryValidation.validation_report(
        create_closed_airfoil(),
    )

    assert isinstance(
        report.messages,
        list,
    )


def test_repr_pass():
    """
    PASS repr.
    """

    report = GeometryValidation.validation_report(
        create_closed_airfoil(),
    )

    assert "PASS" in repr(report)


def test_repr_fail():
    """
    FAIL repr.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert "FAIL" in repr(report)


def test_duplicate_flag_consistency():
    """
    Duplicate flag matches validity.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert report.duplicate_points is True

    assert report.valid is False


def test_success_message_count():
    """
    PASS report has one success message.
    """

    report = GeometryValidation.validation_report(
        create_closed_airfoil(),
    )

    assert len(report.messages) == 1


def test_failure_message_count():
    """
    Invalid report has at least one message.
    """

    coords = np.array(
        [
            [1.0, 0.0],
            [0.0, 0.1],
            [0.0, 0.1],
            [1.0, 0.0],
        ]
    )

    report = GeometryValidation.validation_report(
        coords,
    )

    assert len(report.messages) >= 1


def test_validation_report_repeatability():
    """
    Report is repeatable.
    """

    coords = create_closed_airfoil()

    assert GeometryValidation.validation_report(
        coords,
    ) == GeometryValidation.validation_report(
        coords,
    )


def test_is_valid_repeatability():
    """
    is_valid is repeatable.
    """

    coords = create_closed_airfoil()

    assert GeometryValidation.is_valid(
        coords,
    ) == GeometryValidation.is_valid(
        coords,
    )


def test_duplicate_check_repeatability():
    """
    Duplicate detection is repeatable.
    """

    coords = create_closed_airfoil()

    assert GeometryValidation.check_duplicate_points(
        coords,
    ) == GeometryValidation.check_duplicate_points(
        coords,
    )
