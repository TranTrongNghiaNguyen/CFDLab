from cfdlab.geometry.primitives import Box


def test_box():

    box = Box(
        name="Box",
        length=1.0,
        width=2.0,
        height=3.0,
    )

    assert box.primitive_type == "box"

    assert box.length == 1.0

    assert box.width == 2.0

    assert box.height == 3.0

    assert box.dimension == 3