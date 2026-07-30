import sys
from pathlib import Path

from cfdlab.system import Executable


def test_running_interpreter_exists():
    # `python` is not guaranteed to be on PATH (many Linux installs only ship
    # `python3`), so probe the interpreter actually running the tests.
    assert Executable.exists(Path(sys.executable).name)


def test_unknown_executable():

    assert not Executable.exists(
        "xxxxxxxxxxxxxxxxxxxxx"
    )
