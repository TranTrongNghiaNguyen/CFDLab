"""Extract structured metrics from solver output and collect them into a table.

Solvers print or write text; research needs numbers. An *extractor* pulls named
scalar metrics (CL, CD, residual, iterations, ...) out of a solver's stdout or a
result file using regular expressions. A :class:`ResultTable` gathers one row per
case — its parameters plus its extracted metrics — and can be written to CSV or
JSON for later analysis and plotting.

This module parses text only. It performs no simulation and owns no solver.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
import csv
import io
import json
import re
from typing import Any


class ResultError(ValueError):
    """Raised when a metric cannot be extracted or a table cannot be built."""


@dataclass(frozen=True, slots=True)
class MetricSpec:
    """How to extract one scalar metric, either from text or from a CSV column.

    Two modes are supported because solvers report in both ways:

    * ``pattern`` scrapes the program's console output and must contain exactly
      one capturing group holding the number.
    * ``source`` + ``column`` read a named column out of a CSV history file the
      solver wrote (SU2's ``history.csv``, OpenFOAM's force coefficients). This
      is the reliable route for aerodynamic coefficients, because a screen table
      is formatted for humans and its layout changes between versions.

    ``occurrence`` selects which value to use when several exist: ``"last"`` is
    the default (converged value), ``"first"`` takes the earliest.
    """

    name: str
    pattern: str = ""
    occurrence: str = "last"
    cast: str = "float"
    source: str | None = None
    column: str | None = None

    def __post_init__(self) -> None:
        if not self.name:
            raise ResultError("A metric needs a non-empty name.")
        if self.occurrence not in {"first", "last"}:
            raise ResultError(f"Metric '{self.name}' occurrence must be 'first' or 'last'.")
        if self.cast not in {"float", "int", "str"}:
            raise ResultError(f"Metric '{self.name}' cast must be 'float', 'int', or 'str'.")
        if self.column is not None:
            if not self.source:
                raise ResultError(f"Metric '{self.name}' needs 'source' when reading a 'column'.")
            if self.pattern:
                raise ResultError(f"Metric '{self.name}' cannot use both 'pattern' and 'column'.")
            return
        if not self.pattern:
            raise ResultError(f"Metric '{self.name}' needs either 'pattern' or 'source' plus 'column'.")
        try:
            compiled = re.compile(self.pattern)
        except re.error as error:
            raise ResultError(f"Metric '{self.name}' has an invalid pattern: {error}") from error
        if compiled.groups < 1:
            raise ResultError(f"Metric '{self.name}' pattern needs a capturing group.")


    def _convert(self, raw: str) -> Any:
        if self.cast == "float":
            return float(raw)
        if self.cast == "int":
            return int(raw)
        return raw

    def extract(self, text: str) -> Any | None:
        if self.column is not None:
            return None
        matches = re.findall(self.pattern, text)
        if not matches:
            return None
        raw = matches[0] if self.occurrence == "first" else matches[-1]
        # ``findall`` returns the group directly for single-group patterns.
        try:
            return self._convert(raw if isinstance(raw, str) else raw[0])
        except (TypeError, ValueError) as error:
            raise ResultError(f"Metric '{self.name}' could not parse '{raw}': {error}") from error

    def extract_from_directory(self, directory: str | Path) -> Any | None:
        """Read the configured column from the solver's CSV file.

        Missing file, missing column, or an empty table all yield ``None`` rather
        than an error: a case that failed early legitimately has no coefficient,
        and a sweep must still be able to record that row.
        """

        if self.column is None or not self.source:
            return None
        path = Path(directory) / self.source
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            return None
        rows = list(csv.reader(io.StringIO(text)))
        if len(rows) < 2:
            return None
        # SU2 pads and quotes its history header, e.g. '    "CL"    '.
        header = [cell.strip().strip('"').strip() for cell in rows[0]]
        if self.column not in header:
            return None
        index = header.index(self.column)
        data = rows[1:] if self.occurrence == "first" else list(reversed(rows[1:]))
        for row in data:
            if index >= len(row):
                continue
            raw = row[index].strip().strip('"').strip()
            if not raw:
                continue
            try:
                return self._convert(raw)
            except (TypeError, ValueError) as error:
                raise ResultError(f"Metric '{self.name}' could not parse '{raw}': {error}") from error
        return None


def extract_metrics(text: str, specs: Sequence[MetricSpec], directory: str | Path | None = None) -> dict[str, Any]:
    """Apply every metric spec; missing metrics map to ``None``.

    Text-pattern metrics read ``text``; column metrics read their CSV file inside
    ``directory``, which is where the external program left its output.
    """

    values: dict[str, Any] = {}
    for spec in specs:
        if spec.column is not None:
            values[spec.name] = None if directory is None else spec.extract_from_directory(directory)
        else:
            values[spec.name] = spec.extract(text)
    return values



def _flatten(parameters: Mapping[str, Any], prefix: str = "") -> dict[str, Any]:
    flat: dict[str, Any] = {}
    for key, value in parameters.items():
        path = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(value, Mapping):
            flat.update(_flatten(value, path))
        else:
            flat[path] = value
    return flat


@dataclass(slots=True)
class ResultRow:
    """One case: its flattened parameters and its extracted metrics."""

    label: str
    parameters: dict[str, Any]
    metrics: dict[str, Any]
    succeeded: bool = True

    def flat(self) -> dict[str, Any]:
        row: dict[str, Any] = {"case": self.label, "succeeded": self.succeeded}
        row.update(_flatten(self.parameters))
        row.update(self.metrics)
        return row


@dataclass(slots=True)
class ResultTable:
    """A growing collection of result rows with CSV/JSON export."""

    rows: list[ResultRow] = field(default_factory=list)

    def add(self, row: ResultRow) -> None:
        self.rows.append(row)

    def add_case(self, label: str, parameters: Mapping[str, Any], text: str, specs: Sequence[MetricSpec], succeeded: bool = True, directory: str | Path | None = None) -> ResultRow:
        row = ResultRow(label, dict(parameters), extract_metrics(text, specs, directory), succeeded)
        self.add(row)
        return row

    def columns(self) -> list[str]:
        columns: list[str] = []
        for row in self.rows:
            for key in row.flat():
                if key not in columns:
                    columns.append(key)
        return columns

    def to_csv(self) -> str:
        columns = self.columns()
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in self.rows:
            writer.writerow(row.flat())
        return buffer.getvalue()

    def to_json(self) -> str:
        return json.dumps([row.flat() for row in self.rows], indent=2, default=str)

    def write_csv(self, path: str | Path) -> Path:
        target = Path(path)
        target.write_text(self.to_csv(), encoding="utf-8")
        return target

    def write_json(self, path: str | Path) -> Path:
        target = Path(path)
        target.write_text(self.to_json(), encoding="utf-8")
        return target

    def best(self, metric: str, minimize: bool = True) -> ResultRow | None:
        """Return the row with the smallest (or largest) value of ``metric``."""

        candidates = [row for row in self.rows if isinstance(row.metrics.get(metric), (int, float))]
        if not candidates:
            return None
        return min(candidates, key=lambda row: row.metrics[metric]) if minimize else max(candidates, key=lambda row: row.metrics[metric])


def metrics_from_document(document: Iterable[Mapping[str, Any]]) -> list[MetricSpec]:
    """Build metric specs from a list of TOML/JSON tables.

    Each entry needs ``name`` plus either ``pattern`` (scrape console output) or
    ``source`` and ``column`` (read a solver CSV history file), and may set
    ``occurrence``/``cast``.
    """

    specs: list[MetricSpec] = []
    for entry in document:
        if "name" not in entry:
            raise ResultError("Each metric needs a 'name'.")
        if "pattern" not in entry and "column" not in entry:
            raise ResultError(f"Metric '{entry['name']}' needs either 'pattern' or 'source' plus 'column'.")
        source = entry.get("source")
        column = entry.get("column")
        specs.append(
            MetricSpec(
                str(entry["name"]),
                str(entry.get("pattern", "")),
                str(entry.get("occurrence", "last")),
                str(entry.get("cast", "float")),
                None if source is None else str(source),
                None if column is None else str(column),
            )
        )
    return specs
