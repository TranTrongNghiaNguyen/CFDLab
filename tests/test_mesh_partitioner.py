"""Tests for mesh partitioner."""


def test_import_mesh_partitioner() -> None:
    """MeshPartitioner should be importable."""

    from cfdlab.mesh.partitioner import MeshPartitioner

    assert MeshPartitioner is not None