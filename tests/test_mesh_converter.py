"""Tests for mesh converter."""


def test_import_mesh_converter() -> None:
    """MeshConverter should be importable."""

    from cfdlab.mesh.converter import MeshConverter

    assert MeshConverter is not None