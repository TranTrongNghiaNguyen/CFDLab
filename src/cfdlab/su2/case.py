"""
SU2 simulation case.
"""

from pathlib import Path

from cfdlab.core.base_case import BaseCase
from cfdlab.post import Plotter, Viewer

from .config import SU2Config
from .results import SU2Results
from .solver import SU2Solver


class SU2Case(BaseCase):
    """
    Representation of an SU2 simulation case.
    """

    def __init__(self, case_path: str | Path):

        case_path = Path(case_path)

        # Nếu truyền vào file .cfg
        if case_path.is_file():

            case_directory = case_path.parent
            config_file = case_path

        # Nếu truyền vào thư mục
        else:

            case_directory = case_path

            cfg_files = sorted(case_directory.glob("*.cfg"))

            if not cfg_files:
                raise FileNotFoundError(
                    f"No SU2 configuration (*.cfg) found in:\n" f"{case_directory}"
                )

            config_file = cfg_files[0]

        super().__init__(case_directory)

        self.config = SU2Config(config_file)

        self.solver = SU2Solver()

        self._results = SU2Results(self.case_directory)
        self.plotter = Plotter()

        self.viewer = Viewer()

    def validate(self) -> bool:
        """
        Validate the SU2 case.
        """

        if self.config.filename.exists():

            self.logger.info("SU2 configuration found.")

            return True

        self.logger.warning(f"Configuration not found:\n{self.config.filename}")

        return False

    def run(self):
        """
        Run the SU2 simulation.
        """

        if not self.validate():
            raise FileNotFoundError(self.config.filename)

        self.logger.info("Starting SU2 simulation...")

        self.solver.run(self.config.filename)

        self.logger.info("Simulation completed.")

    def results(self) -> SU2Results:
        """
        Return simulation results.
        """

        self._results.read()

        return self._results

    def plot(self, column: str):
        """
        Plot one simulation variable.
        """

        self.plotter.plot(self.results().dataframe(), column)

    def open(
        self,
        scalars: str | None = None,
    ):
        """
        Open the simulation result.
        """

        self.viewer.open(
            self.case_directory / "flow.vtu",
            scalars=scalars,
        )

    def screenshot(
        self,
        filename="figure.png",
    ):
        """
        Save a screenshot of the flow field.
        """

        self.viewer.screenshot(
            self.case_directory / "flow.vtu",
            filename,
        )

    def clean(self):

        self.logger.info("Cleaning SU2 case...")

    def summary(self):

        super().summary()

        self.logger.info("Solver  : SU2")

        self.logger.info(f"Config  : {self.config.filename.name}")
