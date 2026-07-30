from cfdlab.cad_backend.module_loader import ModuleLoader


def test_load_math():

    loader = ModuleLoader()

    module = loader.load("math")

    assert module.sqrt(16) == 4


def test_load_build123d():

    loader = ModuleLoader()

    module = loader.load("build123d")

    assert module.__name__ == "build123d"