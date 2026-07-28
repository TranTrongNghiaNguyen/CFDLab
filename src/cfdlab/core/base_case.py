"""
Base class for CFD simulation cases.
"""

import shutil
from abc import ABC, abstractmethod
from pathlib import Path

from cfdlab.utils import Timer, get_logger


class BaseCase(ABC):
    """
    Base class for all CFD simulation cases.

    Every solver (SU2, Nektar++, ...) should inherit from this class.
    """

    def __init__(self, case_directory: str | Path):

        self.case_directory = Path(case_directory)

        self.logger = get_logger(self.__class__.__name__)

    @property
    def exists(self) -> bool:
        """
        Check whether the case directory exists.
        """
        return self.case_directory.exists()

    @property
    def is_valid(self) -> bool:
        """
        Check whether the case is valid.

        Derived classes should override this if needed.
        """
        return self.exists

    def summary(self):

        self.logger.info(f"Case    : {self.case_directory}")
        self.logger.info(f"Exists  : {self.exists}")
        self.logger.info(f"Valid   : {self.is_valid}")

    def timer(self, name="Execution"):

        return Timer(name)

    def archive(self, output_file: str | None = None):
        """
        Create a zip archive of the case directory.
        """

        if output_file is None:
            output_file = str(self.case_directory)

        shutil.make_archive(output_file, "zip", self.case_directory)

        self.logger.info(f"Archive created: {output_file}.zip")

    @abstractmethod
    def run(self):
        """
        Run the CFD solver.
        """
        pass

    @abstractmethod
    def clean(self):
        """
        Remove temporary/generated files.
        """
        pass

    @abstractmethod
    def validate(self):
        """
        Validate the case before running.
        """
        pass
