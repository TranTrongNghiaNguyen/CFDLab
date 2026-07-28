from cfdlab.system import Backend


def test_python_backend():

    assert Backend.python("sys")


def test_executable_backend():

    assert Backend.executable("python3")