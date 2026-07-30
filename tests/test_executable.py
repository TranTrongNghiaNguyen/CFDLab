import os

from cfdlab.system import Executable


def test_finds_executable_on_path(tmp_path, monkeypatch):
    # Probing a real interpreter name would assert something about the machine's
    # PATH rather than about Executable: a bare virtualenv exposes `python` only
    # inside its own bin directory, so such a check fails wherever the
    # environment is not activated. Publishing a directory we control keeps the
    # outcome the same everywhere.
    program = tmp_path / "cfdlab-fake-tool"
    program.write_text("#!/bin/sh\nexit 0\n")
    program.chmod(0o755)

    monkeypatch.setenv("PATH", str(tmp_path), prepend=os.pathsep)

    assert Executable.exists("cfdlab-fake-tool")


def test_unknown_executable():

    assert not Executable.exists(
        "xxxxxxxxxxxxxxxxxxxxx"
    )
