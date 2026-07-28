"""Tests for case model."""

from cfdlab.case.model import CFDCase


def test_case_has_uuid():
    """CFDCase should have a unique id."""

    case = CFDCase(name="OpenFOAM Case")

    assert isinstance(case.id, str)
    assert case.id


def test_case_default_values():
    """CFDCase should have default values."""

    case = CFDCase(name="OpenFOAM Case")

    assert case.project_id is None
    assert case.status == "created"


def test_case_has_no_geometry_by_default():
    """CFDCase should not reference a geometry by default."""

    case = CFDCase(name="OpenFOAM Case")

    assert case.geometry_id is None


def test_case_can_store_geometry_id():
    """CFDCase should store a geometry reference."""

    case = CFDCase(name="OpenFOAM Case")

    case.geometry_id = "geometry-1"

    assert case.geometry_id == "geometry-1"