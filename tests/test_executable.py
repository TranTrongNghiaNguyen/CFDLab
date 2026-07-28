from cfdlab.system import Executable


def test_python_exists():

    assert Executable.exists("python")


def test_unknown_executable():

    assert not Executable.exists(
        "xxxxxxxxxxxxxxxxxxxxx"
    )