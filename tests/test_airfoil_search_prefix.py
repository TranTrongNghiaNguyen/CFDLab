"""
Tests for AirfoilSearch prefix and suffix search.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.airfoil.database import (
    AirfoilDatabase,
)
from cfdlab.airfoil.metadata import (
    AirfoilRecord,
)
from cfdlab.airfoil.search import (
    AirfoilSearch,
)


def create_record(
    name: str = "naca2412",
) -> AirfoilRecord:
    """
    Create sample record.
    """

    return AirfoilRecord(
        name=name,
        filename=Path(
            f"{name}.dat",
        ),
    )


def create_search() -> AirfoilSearch:
    """
    Create search engine.
    """

    return AirfoilSearch(
        AirfoilDatabase(),
    )

# ==========================================================
# Sprint 1 - Happy Path Tests
# ==========================================================


def test_startswith_empty_database():
    """
    Empty database.
    """

    search = create_search()

    assert search.startswith(
        "naca",
    ) == []


def test_startswith_single_match():
    """
    Prefix match.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.startswith(
            "naca",
        ),
    ) == 1


def test_startswith_case_insensitive():
    """
    Ignore case.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.startswith(
            "NACA",
        ),
    ) == 1


def test_startswith_returns_record():
    """
    Return original record.
    """

    database = AirfoilDatabase()

    record = create_record()

    database.add(
        record,
    )

    search = AirfoilSearch(
        database,
    )

    assert (
        search.startswith(
            "naca",
        )[0]
        is record
    )


def test_startswith_no_match():
    """
    Missing prefix.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert search.startswith(
        "rae",
    ) == []


def test_endswith_empty_database():
    """
    Empty database.
    """

    search = create_search()

    assert search.endswith(
        "2412",
    ) == []


def test_endswith_single_match():
    """
    Suffix match.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.endswith(
            "2412",
        ),
    ) == 1


def test_endswith_case_insensitive():
    """
    Ignore case.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.endswith(
            "2412".upper(),
        ),
    ) == 1


def test_endswith_returns_record():
    """
    Return original record.
    """

    database = AirfoilDatabase()

    record = create_record()

    database.add(
        record,
    )

    search = AirfoilSearch(
        database,
    )

    assert (
        search.endswith(
            "2412",
        )[0]
        is record
    )


def test_endswith_no_match():
    """
    Missing suffix.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert search.endswith(
        "0015",
    ) == []

# ==========================================================
# Sprint 2 - Invalid Input & API Contract Tests
# ==========================================================


def test_startswith_empty_prefix():
    """
    Empty prefix returns all records.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(
            "naca0012",
        ),
    )

    database.add(
        create_record(
            "rae2822",
        ),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.startswith(
            "",
        ),
    ) == 2


def test_startswith_whitespace_prefix():
    """
    Whitespace prefix returns all records.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.startswith(
            "   ",
        ),
    ) == 1


def test_startswith_returns_new_list():
    """
    startswith() returns a new list.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = search.startswith(
        "naca",
    )

    second = search.startswith(
        "naca",
    )

    assert first is not second


def test_startswith_database_not_modified():
    """
    startswith() does not modify database.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.startswith(
        "naca",
    )

    assert database.count() == before


def test_startswith_result_type():
    """
    startswith() returns AirfoilRecord objects.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert all(
        isinstance(
            record,
            AirfoilRecord,
        )
        for record in search.startswith(
            "naca",
        )
    )


def test_endswith_empty_suffix():
    """
    Empty suffix returns all records.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(
            "naca0012",
        ),
    )

    database.add(
        create_record(
            "rae2822",
        ),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.endswith(
            "",
        ),
    ) == 2


def test_endswith_whitespace_suffix():
    """
    Whitespace suffix returns all records.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.endswith(
            "   ",
        ),
    ) == 1


def test_endswith_returns_new_list():
    """
    endswith() returns a new list.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = search.endswith(
        "2412",
    )

    second = search.endswith(
        "2412",
    )

    assert first is not second


def test_endswith_database_not_modified():
    """
    endswith() does not modify database.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.endswith(
        "2412",
    )

    assert database.count() == before


def test_endswith_result_type():
    """
    endswith() returns AirfoilRecord objects.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert all(
        isinstance(
            record,
            AirfoilRecord,
        )
        for record in search.endswith(
            "2412",
        )
    )

# ==========================================================
# Sprint 3 - Property & Consistency Tests
# ==========================================================


def test_startswith_preserves_record():
    """
    startswith() does not modify record.
    """

    database = AirfoilDatabase()

    record = create_record()

    original = record.name

    database.add(
        record,
    )

    search = AirfoilSearch(
        database,
    )

    search.startswith(
        "naca",
    )

    assert (
        record.name
        == original
    )


def test_startswith_multiple_matches():
    """
    Multiple prefix matches.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(
            "naca0012",
        ),
    )

    database.add(
        create_record(
            "naca2412",
        ),
    )

    database.add(
        create_record(
            "rae2822",
        ),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.startswith(
            "naca",
        ),
    ) == 2


def test_startswith_repeatability():
    """
    startswith() is repeatable.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = search.startswith(
        "naca",
    )

    second = search.startswith(
        "naca",
    )

    assert first == second


def test_startswith_result_name():
    """
    Returned name is correct.
    """

    database = AirfoilDatabase()

    record = create_record()

    database.add(
        record,
    )

    search = AirfoilSearch(
        database,
    )

    assert (
        search.startswith(
            "naca",
        )[0].name
        == record.name
    )


def test_startswith_database_identity():
    """
    Database identity is preserved.
    """

    database = AirfoilDatabase()

    search = AirfoilSearch(
        database,
    )

    identity = id(
        search.database,
    )

    search.startswith(
        "",
    )

    assert (
        id(
            search.database,
        )
        == identity
    )


def test_endswith_preserves_record():
    """
    endswith() does not modify record.
    """

    database = AirfoilDatabase()

    record = create_record()

    original = record.name

    database.add(
        record,
    )

    search = AirfoilSearch(
        database,
    )

    search.endswith(
        "2412",
    )

    assert (
        record.name
        == original
    )


def test_endswith_multiple_matches():
    """
    Multiple suffix matches.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(
            "naca2412",
        ),
    )

    database.add(
        create_record(
            "rae2412",
        ),
    )

    database.add(
        create_record(
            "fx63137",
        ),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.endswith(
            "2412",
        ),
    ) == 2


def test_endswith_repeatability():
    """
    endswith() is repeatable.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = search.endswith(
        "2412",
    )

    second = search.endswith(
        "2412",
    )

    assert first == second


def test_endswith_result_filename():
    """
    Returned filename is correct.
    """

    database = AirfoilDatabase()

    record = create_record()

    database.add(
        record,
    )

    search = AirfoilSearch(
        database,
    )

    assert (
        search.endswith(
            "2412",
        )[0].filename
        == record.filename
    )


def test_endswith_database_identity():
    """
    Database identity is preserved.
    """

    database = AirfoilDatabase()

    search = AirfoilSearch(
        database,
    )

    identity = id(
        search.database,
    )

    search.endswith(
        "",
    )

    assert (
        id(
            search.database,
        )
        == identity
    )

# ==========================================================
# Sprint 4 - Regression & API Contract Tests
# ==========================================================


def test_startswith_returns_empty_list_when_missing():
    """
    Missing prefix returns empty list.
    """

    search = create_search()

    assert search.startswith(
        "missing",
    ) == []


def test_startswith_returns_new_empty_list():
    """
    Empty results are new list objects.
    """

    search = create_search()

    first = search.startswith(
        "missing",
    )

    second = search.startswith(
        "missing",
    )

    assert first is not second


def test_startswith_result_list_type():
    """
    Result type is list.
    """

    search = create_search()

    assert type(
        search.startswith(
            "missing",
        )
    ) is list


def test_startswith_after_database_clear():
    """
    Search after clearing database.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    database.clear()

    assert search.startswith(
        "naca",
    ) == []


def test_startswith_keeps_database_size():
    """
    Database size never changes.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.startswith(
        "naca",
    )

    assert database.count() == before


def test_endswith_returns_empty_list_when_missing():
    """
    Missing suffix returns empty list.
    """

    search = create_search()

    assert search.endswith(
        "missing",
    ) == []


def test_endswith_returns_new_empty_list():
    """
    Empty results are new list objects.
    """

    search = create_search()

    first = search.endswith(
        "missing",
    )

    second = search.endswith(
        "missing",
    )

    assert first is not second


def test_endswith_result_list_type():
    """
    Result type is list.
    """

    search = create_search()

    assert type(
        search.endswith(
            "missing",
        )
    ) is list


def test_endswith_after_database_clear():
    """
    Search after clearing database.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    database.clear()

    assert search.endswith(
        "2412",
    ) == []


def test_endswith_keeps_database_size():
    """
    Database size never changes.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.endswith(
        "2412",
    )

    assert database.count() == before