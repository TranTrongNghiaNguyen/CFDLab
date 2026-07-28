"""Tests for material provider."""


def test_import_material_provider() -> None:
    """MaterialProvider should be importable."""

    from cfdlab.material.provider import MaterialProvider

    assert MaterialProvider is not None