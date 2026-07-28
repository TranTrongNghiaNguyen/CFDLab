from pathlib import Path

from cfdlab.mesh.io import MeshIO


def test_mesh_io_exists():
    mesh_io = MeshIO()

    assert mesh_io is not None