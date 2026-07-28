from cfdlab.geometry.primitives import Cone


def test_cone():

    cone = Cone(
        name="Cone",
        bottom_radius=2.0,
        top_radius=1.0,
        height=4.0,
    )

    assert cone.primitive_type == "cone"

    assert cone.bottom_radius == 2.0

    assert cone.top_radius == 1.0

    assert cone.height == 4.0