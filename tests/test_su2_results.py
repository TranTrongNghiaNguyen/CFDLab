# tests/test_su2_results.py

from __future__ import annotations

from pathlib import Path

from cfdlab.su2.results import SU2Results


def make_history(tmp_path: Path) -> Path:
    """
    Create a minimal SU2 history.csv file.
    """

    history = tmp_path / "history.csv"

    history.write_text(
        "\n".join(
            [
                "Iteration,CL,CD,RMS_DENSITY",
                "0,0.10,0.020,1.0",
                "1,0.20,0.030,0.5",
                "2,0.30,0.040,0.1",
            ]
        )
    )

    return history


def test_read(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    results.read()

    assert results.data is not None


def test_columns(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    assert results.columns == [
        "Iteration",
        "CL",
        "CD",
        "RMS_DENSITY",
    ]


def test_has_column(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    assert results.has_column("CL")

    assert results.has_column("CD")

    assert not results.has_column("CMz")


def test_get(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    column = results.get("CL")

    assert list(column) == [
        0.10,
        0.20,
        0.30,
    ]


def test_get_returns_default(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    assert results.get("ABC") is None

    assert results.get("ABC", 123) == 123


def test_iterations(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    assert list(results.iterations) == [
        0,
        1,
        2,
    ]


def test_coefficients(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    coeffs = results.coefficients

    assert set(coeffs.keys()) == {
        "CL",
        "CD",
    }


def test_final_coefficients(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    final = results.final_coefficients

    assert final["CL"] == 0.30

    assert final["CD"] == 0.040


def test_residuals(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    residuals = results.residuals

    assert "RMS_DENSITY" in residuals

    assert residuals["RMS_DENSITY"].iloc[-1] == 0.1


def test_last(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    assert results.last("CL") == 0.30

    assert results.last("CD") == 0.040


def test_getitem(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    assert results["CL"].iloc[-1] == 0.30


def test_head(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    head = results.head(2)

    assert len(head) == 2


def test_tail(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    tail = results.tail(2)

    assert len(tail) == 2


def test_dataframe(tmp_path):

    make_history(tmp_path)

    results = SU2Results(tmp_path)

    dataframe = results.dataframe()

    assert dataframe.shape == (
        3,
        4,
    )


def test_missing_history_file(tmp_path):

    results = SU2Results(tmp_path)

    import pytest

    with pytest.raises(FileNotFoundError):
        results.read()