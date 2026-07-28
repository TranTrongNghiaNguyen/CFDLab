from cfdlab.geometry.primitives import Sphere


def test_sphere():

    sphere = Sphere(
        name="Sphere",
        radius=5.0,
    )

    assert sphere.primitive_type == "sphere"

    assert sphere.radius == 5.0