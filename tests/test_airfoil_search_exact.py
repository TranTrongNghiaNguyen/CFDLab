"""
Tests for AirfoilSearch.exact().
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


def test_exact_empty_database():
    """
    Empty database.
    """

    search = create_search()

    assert search.exact(
        "naca2412",
    ) == []


def test_exact_single_match():
    """
    Find one record.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    results = search.exact(
        "naca2412",
    )

    assert len(
        results,
    ) == 1


def test_exact_returns_record():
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
        search.exact(
            "naca2412",
        )[0]
        is record
    )


def test_exact_case_insensitive():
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
        search.exact(
            "NACA2412",
        ),
    ) == 1


def test_exact_whitespace():
    """
    Ignore whitespace.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.exact(
            "  naca2412  ",
        ),
    ) == 1


def test_exact_returns_list():
    """
    Return list.
    """

    search = create_search()

    assert isinstance(
        search.exact(
            "naca2412",
        ),
        list,
    )


def test_exact_no_match():
    """
    Missing record.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert search.exact(
        "rae2822",
    ) == []


def test_exact_database_reference():
    """
    Database reference.
    """

    database = AirfoilDatabase()

    search = AirfoilSearch(
        database,
    )

    assert (
        search.database
        is database
    )


def test_exact_full_name_required():
    """
    Partial name does not match.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert search.exact(
        "2412",
    ) == []


def test_exact_returns_airfoil_record():
    """
    Return AirfoilRecord.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    results = search.exact(
        "naca2412",
    )

    assert isinstance(
        results[0],
        AirfoilRecord,
    )

# ==========================================================
# Sprint 2 - Invalid Input & API Contract Tests
# ==========================================================


def test_exact_empty_keyword():
    """
    Empty keyword returns no match.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert search.exact(
        "",
    ) == []


def test_exact_whitespace_keyword():
    """
    Whitespace keyword returns no match.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert search.exact(
        "   ",
    ) == []


def test_exact_returns_new_list():
    """
    Returns a new list every call.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = search.exact(
        "naca2412",
    )

    second = search.exact(
        "naca2412",
    )

    assert first is not second


def test_exact_result_preserves_object():
    """
    Returned object is original record.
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
        search.exact(
            "naca2412",
        )[0]
        is record
    )


def test_exact_database_not_modified():
    """
    exact() does not modify database.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.exact(
        "naca2412",
    )

    assert database.count() == before


def test_exact_no_side_effect():
    """
    exact() has no side effect.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    names = database.list()

    search = AirfoilSearch(
        database,
    )

    search.exact(
        "naca2412",
    )

    assert database.list() == names


def test_exact_repeatability():
    """
    exact() is repeatable.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert (
        search.exact(
            "naca2412",
        )
        ==
        search.exact(
            "naca2412",
        )
    )


def test_exact_result_type():
    """
    Result contains AirfoilRecord.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    results = search.exact(
        "naca2412",
    )

    assert all(
        isinstance(
            record,
            AirfoilRecord,
        )
        for record in results
    )


def test_exact_missing_name():
    """
    Missing airfoil returns empty list.
    """

    search = create_search()

    assert search.exact(
        "does_not_exist",
    ) == []


def test_exact_database_identity():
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

    search.exact(
        "",
    )

    assert (
        id(
            search.database,
        )
        == identity
    )

# ==========================================================
# Sprint 3 - Property & Consistency Tests
# ==========================================================


def test_exact_preserves_record():
    """
    exact() does not modify record.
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

    search.exact(
        "naca2412",
    )

    assert (
        record.name
        == original
    )


def test_exact_result_length():
    """
    Result length is correct.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.exact(
            "naca2412",
        ),
    ) == 1


def test_exact_multiple_records():
    """
    Find one among many.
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

    results = search.exact(
        "naca2412",
    )

    assert len(
        results,
    ) == 1

    assert (
        results[0].name
        == "naca2412"
    )


def test_exact_returns_same_instance():
    """
    Returned object is original instance.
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
        search.exact(
            "naca2412",
        )[0]
        is record
    )


def test_exact_repeatable_result():
    """
    Result ordering is repeatable.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = search.exact(
        "naca2412",
    )

    second = search.exact(
        "naca2412",
    )

    assert first == second


def test_exact_result_name():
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
        search.exact(
            "naca2412",
        )[0].name
        == "naca2412"
    )


def test_exact_result_filename():
    """
    Filename is preserved.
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
        search.exact(
            "naca2412",
        )[0].filename
        == record.filename
    )


def test_exact_database_count_unchanged():
    """
    Database size is unchanged.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.exact(
        "naca2412",
    )

    assert (
        database.count()
        == before
    )


def test_exact_empty_result_type():
    """
    Empty result is a list.
    """

    search = create_search()

    result = search.exact(
        "missing",
    )

    assert result == []

    assert isinstance(
        result,
        list,
    )


def test_exact_full_name_only():
    """
    Prefix does not match.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert search.exact(
        "naca",
    ) == []

# ==========================================================
# Sprint 4 - Regression & API Contract Tests
# ==========================================================


def test_exact_returns_empty_list_when_missing():
    """
    Missing record returns empty list.
    """

    search = create_search()

    assert search.exact(
        "missing",
    ) == []


def test_exact_returns_new_empty_list():
    """
    Empty results are new list objects.
    """

    search = create_search()

    first = search.exact(
        "missing",
    )

    second = search.exact(
        "missing",
    )

    assert first is not second


def test_exact_result_list_type():
    """
    Result type is list.
    """

    search = create_search()

    assert type(
        search.exact(
            "missing",
        )
    ) is list


def test_exact_after_database_clear():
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

    assert search.exact(
        "naca2412",
    ) == []


def test_exact_result_name_consistency():
    """
    Returned record name is correct.
    """

    database = AirfoilDatabase()

    record = create_record()

    database.add(
        record,
    )

    search = AirfoilSearch(
        database,
    )

    result = search.exact(
        "naca2412",
    )

    assert result[0].name == record.name


def test_exact_result_filename_consistency():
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

    result = search.exact(
        "naca2412",
    )

    assert (
        result[0].filename
        == record.filename
    )


def test_exact_multiple_calls_same_length():
    """
    Multiple calls return same length.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = len(
        search.exact(
            "naca2412",
        ),
    )

    second = len(
        search.exact(
            "naca2412",
        ),
    )

    assert first == second


def test_exact_database_reference_preserved():
    """
    Database reference is preserved.
    """

    database = AirfoilDatabase()

    search = AirfoilSearch(
        database,
    )

    search.exact(
        "missing",
    )

    assert (
        search.database
        is database
    )


def test_exact_keeps_database_size():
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

    search.exact(
        "naca2412",
    )

    after = database.count()

    assert before == after


def test_exact_returns_original_instance():
    """
    Returned object is original instance.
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
        search.exact(
            "naca2412",
        )[0]
        is record
    )