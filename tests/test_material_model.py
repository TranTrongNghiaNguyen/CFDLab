"""Tests for material model."""


def test_import_material_model() -> None:
    """MaterialModel should be importable."""

    from cfdlab.material.model import MaterialModel

    assert MaterialModel is not None