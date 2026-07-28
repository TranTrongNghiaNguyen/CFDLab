from cfdlab.system import Dependency


def test_python_exists():

    assert Dependency.installed("sys")


def test_unknown_package():

    assert not Dependency.installed(
        "xxxxxxxxxxxxxxxxxxxx"
    )