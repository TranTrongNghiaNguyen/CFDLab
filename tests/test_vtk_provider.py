"""Tests for VTK provider."""


def test_import_vtk_provider() -> None:
    """VTKProvider should be importable."""

    from cfdlab.mesh.vtk_provider import VTKProvider

    assert VTKProvider is not None