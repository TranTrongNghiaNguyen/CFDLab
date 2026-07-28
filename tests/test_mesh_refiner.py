"""Tests for mesh refiner."""


def test_import_mesh_refiner() -> None:
    """MeshRefiner should be importable."""

    from cfdlab.mesh.refiner import MeshRefiner

    assert MeshRefiner is not None