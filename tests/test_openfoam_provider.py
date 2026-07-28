"""Tests for OpenFOAM provider."""


def test_import_openfoam_provider() -> None:
    """OpenFOAMProvider should be importable."""

    from cfdlab.mesh.openfoam_provider import OpenFOAMProvider

    assert OpenFOAMProvider is not None