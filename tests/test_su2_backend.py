from pathlib import Path

from cfdlab.su2 import SU2Backend
from cfdlab.su2.config import SU2Config
from cfdlab.su2.results import SU2Results


class DummySolver:
    def __init__(self):
        self.calls = []

    def run(self, filename):
        self.calls.append(Path(filename))


class DummyCase:
    def __init__(self, filename):
        self.config = SU2Config(filename)
        self.case_directory = Path(filename).parent


    def test_backend_name():

        backend = SU2Backend(
            solver=DummySolver(),
        )

        assert backend.name == "su2"


    def test_write_case(tmp_path):

        cfg = tmp_path / "config.cfg"

        case = DummyCase(cfg)
        case.config["MACH_NUMBER"] = 0.5

        backend = SU2Backend(
            solver=DummySolver(),
        )

        backend.write_case(case)

        assert cfg.exists()


    def test_run_case(tmp_path):

        cfg = tmp_path / "config.cfg"
        cfg.write_text("")

        case = DummyCase(cfg)

        solver = DummySolver()

        backend = SU2Backend(
            solver=solver,
        )

        backend.run(case)

        assert solver.calls == [cfg]

    def test_read_results(tmp_path):

        history = tmp_path / "history.csv"

        history.write_text(
            '"Iter","CL"\n'
            "1,0.50\n"
            "2,0.60\n"
        )

        case = DummyCase(tmp_path / "config.cfg")

        backend = SU2Backend(
            solver=DummySolver(),
        )

        results = backend.read_results(case)

        assert results.last("CL") == 0.60