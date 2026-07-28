"""Tests for mesh quality."""


def test_import_mesh_quality() -> None:
    """MeshQuality should be importable."""

    from cfdlab.mesh.quality import MeshQuality

    assert MeshQuality is not None