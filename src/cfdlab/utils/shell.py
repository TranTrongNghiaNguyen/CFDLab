"""
Shell command execution utilities.
"""

import subprocess

from .logger import get_logger

logger = get_logger()


def run_command(command: str, cwd: str | None = None) -> int:
    """
    Execute a shell command.

    Parameters
    ----------
    command : str
        Command to execute.

    cwd : str, optional
        Working directory.

    Returns
    -------
    int
        Return code.
    """

    logger.info(f"Running: {command}")

    result = subprocess.run(
        command,
        shell=True,
        cwd=cwd,
    )

    if result.returncode == 0:
        logger.info("Finished successfully.")

    else:
        logger.error(f"Command failed with code {result.returncode}")

    return result.returncode
