"""
Interface to the SU2 CFD solver.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from cfdlab.system.subprocess_executor import SubprocessExecutor
from pathlib import Path

from cfdlab.utils import get_logger


class SU2Solver:
    """
    Interface to the SU2 CFD solver.
    """

    def __init__(self, executable: str | None = None):
        """
        Parameters
        ----------
        executable : str | None
            Path to SU2_CFD executable.
            If None, CFDLab searches for it the first time the solver is used.
        """

        self.logger = get_logger(self.__class__.__name__)

        self._executable = executable

        self._process = SubprocessExecutor()

    @property
    def executable(self) -> str:
        """
        Path to SU2_CFD, located on first use.

        Deliberately not resolved in ``__init__``. Constructing this class
        describes an intent to drive SU2; it does not claim SU2 is installed.
        Searching eagerly made the object impossible to create on a machine
        without the binary, which is how ``BackendRegistry`` ended up empty on
        any such machine. The search still happens, and still raises the same
        error, at the point where the executable is actually needed.
        """

        if self._executable is None:
            self._executable = self._find_executable()

        return self._executable

    @executable.setter
    def executable(self, value: str | None) -> None:

        self._executable = value

    def _find_executable(self) -> str:
        """
        Locate the SU2_CFD executable.
        """

        # Search in PATH
        exe = shutil.which("SU2_CFD")
        if exe:
            return exe

        # Search SU2_HOME
        su2_home = os.environ.get("SU2_HOME")

        if su2_home:

            candidate = Path(su2_home) / "bin" / "SU2_CFD"

            if candidate.exists():
                return str(candidate)

        raise FileNotFoundError(
            "Cannot find SU2_CFD. " "Please add it to PATH or define SU2_HOME."
        )

    def version(self) -> str:
        """
        Return the SU2 version.
        """

        try:

            result = self._process.execute(
                [
                    self.executable,
                    "-h",
                ]
            )

            if not result.succeeded:
                return "Unknown"

            try:
                return result.stdout.splitlines()[0].strip()
            except IndexError:
                return "Unknown"

            return result.stdout.splitlines()[0].strip()

        except (
            subprocess.CalledProcessError,
            FileNotFoundError,
            IndexError,
        ):

            return "Unknown"

    def run(self, config: str | Path):
        """
        Run an SU2 simulation.
        """

        config = Path(config)

        if not config.exists():
            raise FileNotFoundError(config)

        self.logger.info(f"Running SU2 case: {config.parent}")
        self.logger.info(f"Configuration    : {config.name}")

        result = self._process.execute(
            [
                self.executable,
                config.name,
            ],
            cwd=config.parent,
        )

        if not result.succeeded:
            raise RuntimeError(
                result.stderr
                or f"SU2 exited with code {result.returncode}"
            )

        self.logger.info("Simulation finished.")

    def __repr__(self):

        # Reads the unresolved field: repr must not go looking for a binary,
        # and must not raise on a machine where SU2 is absent.
        return f"SU2Solver(" f"executable='{self._executable}'" f")"
