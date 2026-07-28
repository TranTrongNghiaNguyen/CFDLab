"""Tests for mesh statistics."""


def test_import_mesh_statistics() -> None:
    """MeshStatistics should be importable."""

    from cfdlab.mesh.statistics import MeshStatistics

    assert MeshStatistics is not None