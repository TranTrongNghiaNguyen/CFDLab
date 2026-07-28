from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from cfdlab.su2.providers.results_provider import SU2ResultsProvider


def make_history(tmp_path: Path):

    history = tmp_path / "history.csv"

    history.write_text(
        "\n".join(
            [
                "Iteration,CL,CD",
                "0,0.10,0.02",
                "1,0.20,0.03",
            ]
        )
    )


def make_case(tmp_path: Path):

    return SimpleNamespace(
        case_directory=tmp_path,
    )


def test_read_returns_results(tmp_path):

    make_history(tmp_path)

    provider = SU2ResultsProvider()

    results = provider.read(make_case(tmp_path))

    assert results.last("CL") == 0.20


def test_read_uses_cache(tmp_path):

    make_history(tmp_path)

    provider = SU2ResultsProvider()

    r1 = provider.read(make_case(tmp_path))
    r2 = provider.read(make_case(tmp_path))

    assert r1 is r2


def test_refresh_returns_new_instance(tmp_path):

    make_history(tmp_path)

    provider = SU2ResultsProvider()

    r1 = provider.read(make_case(tmp_path))
    r2 = provider.refresh(make_case(tmp_path))

    assert r1 is not r2


def test_clear_cache(tmp_path):

    make_history(tmp_path)

    provider = SU2ResultsProvider()

    provider.read(make_case(tmp_path))

    assert provider._cache

    provider.clear_cache()

    assert provider._cache == {}


def test_name():

    provider = SU2ResultsProvider()

    assert provider.name == "su2.results"


def test_available():

    provider = SU2ResultsProvider()

    assert provider.available() is True