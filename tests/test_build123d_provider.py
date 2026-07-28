from cfdlab.geometry.primitives import Box
from cfdlab.providers.cad import Build123dProvider


def test_build_box():

    provider = Build123dProvider()

    solid = provider.create(
        Box(
            name="box",
            length=1,
            width=2,
            height=3,
        )
    )

    assert solid is not None


def test_provider_name():

    provider = Build123dProvider()

    assert provider.name == "build123d"


def test_provider_available():

    provider = Build123dProvider()

    assert provider.available()


def test_provider_available():

    provider = Build123dProvider()

    assert provider.available()


def test_export_step(tmp_path):

    provider = Build123dProvider()

    model = provider.create(
        Box(
            name="box",
            length=1,
            width=2,
            height=3,
        )
    )

    outfile = tmp_path / "box.step"

    provider.export_file(
        model,
        outfile,
    )

    assert outfile.exists()