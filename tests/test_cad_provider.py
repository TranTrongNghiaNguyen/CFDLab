from cfdlab.providers.cad import CADProvider


def test_cad_provider_is_abstract():

    assert CADProvider.__abstractmethods__