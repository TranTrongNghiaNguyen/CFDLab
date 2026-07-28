from cfdlab.geometry.primitives import Cylinder


def test_cylinder():

    cylinder = Cylinder(
        name="Cylinder",
        radius=0.5,
        height=2.0,
    )

    assert cylinder.primitive_type == "cylinder"

    assert cylinder.radius == 0.5

    assert cylinder.height == 2.0