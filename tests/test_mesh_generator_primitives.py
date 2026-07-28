from cfdlab.geometry.primitives import (
    Box,
    Cylinder,
    Sphere,
    Cone,
)

from cfdlab.mesh import MeshGenerator


def test_generate_box_mesh():

    box = Box(
        name="box",
        length=1.0,
        width=2.0,
        height=3.0,
    )

    mesh = MeshGenerator().generate(box)

    assert mesh.n_nodes > 0
    assert mesh.n_elements > 0


def test_generate_cylinder_mesh():

    cylinder = Cylinder(
        name="cylinder",
        radius=1.0,
        height=2.0,
    )

    mesh = MeshGenerator().generate(cylinder)

    assert mesh.n_nodes > 0
    assert mesh.n_elements > 0


def test_generate_sphere_mesh():

    sphere = Sphere(
        name="sphere",
        radius=1.0,
    )

    mesh = MeshGenerator().generate(sphere)

    assert mesh.n_nodes > 0
    assert mesh.n_elements > 0


def test_generate_cone_mesh():

    cone = Cone(
        name="cone",
        bottom_radius=1.0,
        top_radius=0.0,
        height=2.0,
    )

    mesh = MeshGenerator().generate(cone)

    assert mesh.n_nodes > 0
    assert mesh.n_elements > 0