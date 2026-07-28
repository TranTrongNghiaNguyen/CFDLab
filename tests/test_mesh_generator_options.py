from cfdlab.geometry.primitives import Box
from cfdlab.mesh import MeshGenerator


def test_generate_box_with_mesh_size():

    box = Box(
        name="box",
        length=1,
        width=1,
        height=1,
    )

    mesh = MeshGenerator().generate(
        box,
        options={
            "mesh_size": 0.1,
        },
    )

    assert mesh.n_nodes > 0
    assert mesh.n_elements > 0


def test_generate_box_second_order():

    box = Box(
        name="box",
        length=1,
        width=1,
        height=1,
    )

    mesh = MeshGenerator().generate(
        box,
        options={
            "order": 2,
        },
    )

    assert mesh.n_nodes > 0