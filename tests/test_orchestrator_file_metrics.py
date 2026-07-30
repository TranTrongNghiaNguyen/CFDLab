from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.orchestrator.cli import _run, _solve_directory, _sweep

from cfdlab.orchestrator.config import load_project_config
from cfdlab.orchestrator.results import MetricSpec, ResultError, ResultTable, extract_metrics, metrics_from_document
from cfdlab.orchestrator.watch import ProjectWatcher

# SU2 pads and quotes its history header and pads every data cell. Metrics have
# to survive that formatting verbatim, so the fixture reproduces it exactly
# rather than using a tidied-up CSV.
SU2_HISTORY = """"Time_Iter","Inner_Iter",    "rms[Rho]"    ,       "CD"       ,       "CL"       
          0,           0,      -1.10000000,     0.01000000000,      0.1000000000
          0,         249,      -2.40474992,   -0.004771069504,      0.2416131628
"""


def test_column_metric_reads_last_row_of_a_padded_solver_history(tmp_path: Path) -> None:
    (tmp_path / "history.csv").write_text(SU2_HISTORY, encoding="utf-8")
    specs = [MetricSpec("CL", source="history.csv", column="CL"), MetricSpec("CD", source="history.csv", column="CD")]

    values = extract_metrics("", specs, tmp_path)

    assert values["CL"] == pytest.approx(0.2416131628)
    assert values["CD"] == pytest.approx(-0.004771069504)


def test_column_metric_can_take_the_first_row(tmp_path: Path) -> None:
    (tmp_path / "history.csv").write_text(SU2_HISTORY, encoding="utf-8")

    spec = MetricSpec("CL", source="history.csv", column="CL", occurrence="first")

    assert spec.extract_from_directory(tmp_path) == pytest.approx(0.1)


def test_column_metric_is_none_when_the_solver_wrote_nothing(tmp_path: Path) -> None:
    """A case that died before writing history must still produce a row."""

    spec = MetricSpec("CL", source="history.csv", column="CL")

    assert spec.extract_from_directory(tmp_path) is None

    (tmp_path / "history.csv").write_text('"Inner_Iter","CD"\n1,0.5\n', encoding="utf-8")
    assert spec.extract_from_directory(tmp_path) is None


def test_pattern_and_column_metrics_coexist_in_one_table(tmp_path: Path) -> None:
    (tmp_path / "history.csv").write_text(SU2_HISTORY, encoding="utf-8")
    specs = [MetricSpec("CL", source="history.csv", column="CL"), MetricSpec("cells", pattern=r"(\d+) cells", cast="int")]
    table = ResultTable()

    table.add_case("aoa=2", {"solve": {"aoa": 2.0}}, "wrote 4688 cells", specs, True, tmp_path)

    row = table.rows[0].flat()
    assert row["CL"] == pytest.approx(0.2416131628)
    assert row["cells"] == 4688
    assert row["solve.aoa"] == 2.0


def test_metric_document_rejects_a_spec_that_names_neither_source_nor_pattern() -> None:
    with pytest.raises(ResultError):
        metrics_from_document([{"name": "CL"}])
    with pytest.raises(ResultError):
        metrics_from_document([{"name": "CL", "column": "CL"}])
    with pytest.raises(ResultError):
        metrics_from_document([{"name": "CL", "pattern": r"CL\s*=\s*([-\d.]+)", "source": "h.csv", "column": "CL"}])


def test_metric_document_builds_a_column_spec() -> None:
    specs = metrics_from_document([{"name": "CL", "source": "history.csv", "column": "CL", "occurrence": "last"}])

    assert specs[0].column == "CL" and specs[0].source == "history.csv"


def _project(tmp_path: Path, body: str) -> ProjectWatcher:
    project = tmp_path / "project.toml"
    project.write_text(body, encoding="utf-8")
    return ProjectWatcher(load_project_config(project))


def test_solve_directory_follows_the_solver_backend_cwd(tmp_path: Path) -> None:
    (tmp_path / "run").mkdir()
    watcher = _project(
        tmp_path,
        """
[parameters.solve]
aoa = 2.0

[backends.solver]
command = ["echo", "solve"]
cwd = "run"

[workflow]
solve = "solver"
""",
    )

    assert _solve_directory(watcher.engine) == tmp_path / "run"


def test_sweep_reads_each_case_output_before_the_next_case_overwrites_it(tmp_path: Path) -> None:
    """Every row must carry its own case's number, not the last case's.

    The stand-in solver writes its angle of attack into history.csv, so a row
    whose CL does not equal its own aoa proves the metric was scraped after a
    later case had already replaced the file.
    """

    watcher = _project(
        tmp_path,
        """
[parameters.solve]
aoa = 0.0

[backends.solver]
command = ["sh", "-c", 'printf "CL\\n%s\\n" {solve.aoa} > history.csv']

[workflow]
solve = "solver"

[[metrics]]
name = "CL"
source = "history.csv"
column = "CL"

[study]
design = "full_factorial"

[[study.factor]]
path = "solve.aoa"
values = [1.0, 2.0, 3.0]
""",
    )

    assert _sweep(watcher, tmp_path / "out.csv") == 0

    rows = [line.split(",") for line in (tmp_path / "out.csv").read_text(encoding="utf-8").splitlines()]
    header = rows[0]
    aoa_column, cl_column = header.index("solve.aoa"), header.index("CL")
    assert [(row[aoa_column], row[cl_column]) for row in rows[1:]] == [("1.0", "1.0"), ("2.0", "2.0"), ("3.0", "3.0")]


def test_a_bad_template_placeholder_reports_an_error_instead_of_killing_the_session(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The prompt holds live state, so an editing mistake must not end the run."""

    (tmp_path / "case.cfg.in").write_text("AOA= {solve.angle_of_attack}\n", encoding="utf-8")
    watcher = _project(
        tmp_path,
        """
[parameters.solve]
aoa = 2.0

[backends.solver]
command = ["echo", "solve"]
templates = [{ template = "case.cfg.in", output = "case.cfg" }]

[workflow]
solve = "solver"
""",
    )

    _run(watcher, ["run"])

    assert "cannot run" in capsys.readouterr().out
    assert watcher.engine.parameters["solve"]["aoa"] == 2.0
