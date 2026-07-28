"""Tests for mesh analyzer."""


def test_import_mesh_analyzer() -> None:
    """MeshAnalyzer should be importable."""

    from cfdlab.mesh.analyzer import MeshAnalyzer

    assert MeshAnalyzer is not None