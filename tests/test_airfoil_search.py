"""
Tests for AirfoilSearch.
"""

from __future__ import annotations

from pathlib import Path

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
    Create a sample airfoil record.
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

    database = AirfoilDatabase()

    return AirfoilSearch(
        database,
    )


# ==========================================================
# Sprint 1 - Happy Path Tests
# ==========================================================


def test_search_empty_database():
    """
    Empty database returns no matches.
    """

    search = create_search()

    assert search.search(
        "naca",
    ) == []


def test_search_single_match():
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

    results = search.search(
        "2412",
    )

    assert len(
        results,
    ) == 1


def test_search_returns_record():
    """
    Return AirfoilRecord.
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
        search.search(
            "2412",
        )[0]
        is record
    )


def test_search_case_insensitive():
    """
    Search ignores case.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.search(
            "NACA",
        ),
    ) == 1


def test_search_partial_name():
    """
    Partial search.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.search(
            "aca",
        ),
    ) == 1


def test_search_multiple_matches():
    """
    Multiple matches.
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

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.search(
            "naca",
        ),
    ) == 2


def test_search_no_match():
    """
    No matching record.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert search.search(
        "rae",
    ) == []


def test_search_returns_list():
    """
    Return list.
    """

    search = create_search()

    assert isinstance(
        search.search(
            "naca",
        ),
        list,
    )


def test_search_database_reference():
    """
    Search owns database reference.
    """

    database = AirfoilDatabase()

    search = AirfoilSearch(
        database,
    )

    assert (
        search.database
        is database
    )


def test_search_whitespace():
    """
    Ignore surrounding whitespace.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.search(
            " 2412 ",
        ),
    ) == 1

# ==========================================================
# Sprint 2 - Invalid Input Tests
# ==========================================================


import pytest


def test_search_missing_keyword():
    """
    Missing keyword returns no matches.
    """

    search = create_search()

    assert search.search(
        "missing",
    ) == []


def test_search_empty_keyword():
    """
    Empty keyword returns all records.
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
        search.search(
            "",
        ),
    ) == 2


def test_search_whitespace_keyword():
    """
    Whitespace keyword returns all records.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.search(
            "   ",
        ),
    ) == 1


def test_search_returns_new_list():
    """
    Search returns a new list.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = search.search(
        "naca",
    )

    second = search.search(
        "naca",
    )

    assert first is not second


def test_search_result_preserves_object():
    """
    Search does not copy records.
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
        search.search(
            "naca",
        )[0]
        is record
    )


def test_search_result_order():
    """
    Results follow database order.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(
            "rae2822",
        ),
    )

    database.add(
        create_record(
            "naca2412",
        ),
    )

    search = AirfoilSearch(
        database,
    )

    results = search.search(
        "a",
    )

    assert [
        record.name
        for record in results
    ] == [
        "naca2412",
        "rae2822",
    ]


def test_search_repeatability():
    """
    Search is repeatable.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert (
        search.search(
            "2412",
        )
        ==
        search.search(
            "2412",
        )
    )


def test_search_database_not_modified():
    """
    Search does not modify database.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.search(
        "2412",
    )

    assert database.count() == before


def test_search_no_side_effect():
    """
    Search has no side effect.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    names = database.list()

    search = AirfoilSearch(
        database,
    )

    search.search(
        "2412",
    )

    assert database.list() == names


def test_search_returns_airfoil_record():
    """
    Search returns AirfoilRecord objects.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    results = search.search(
        "2412",
    )

    assert all(
        isinstance(
            record,
            AirfoilRecord,
        )
        for record in results
    )

# ==========================================================
# Sprint 3 - Property & Consistency Tests
# ==========================================================


def test_search_preserves_record():
    """
    Search does not modify record.
    """

    database = AirfoilDatabase()

    record = create_record()

    original_name = record.name

    database.add(
        record,
    )

    search = AirfoilSearch(
        database,
    )

    search.search(
        "2412",
    )

    assert (
        record.name
        == original_name
    )


def test_search_multiple_keywords():
    """
    Different keywords return expected matches.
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
        search.search(
            "naca",
        ),
    ) == 1

    assert len(
        search.search(
            "rae",
        ),
    ) == 1


def test_search_result_length():
    """
    Result length is correct.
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

    search = AirfoilSearch(
        database,
    )

    results = search.search(
        "naca",
    )

    assert len(
        results,
    ) == 2


def test_search_database_identity():
    """
    Database reference is preserved.
    """

    database = AirfoilDatabase()

    search = AirfoilSearch(
        database,
    )

    identity = id(
        search.database,
    )

    search.search(
        "",
    )

    assert (
        id(
            search.database,
        )
        == identity
    )


def test_search_returns_same_record_instances():
    """
    Returned records are original instances.
    """

    database = AirfoilDatabase()

    first = create_record(
        "naca0012",
    )

    second = create_record(
        "naca2412",
    )

    database.add(
        first,
    )

    database.add(
        second,
    )

    search = AirfoilSearch(
        database,
    )

    results = search.search(
        "naca",
    )

    assert results[0] is first

    assert results[1] is second


def test_search_repeatable_result_order():
    """
    Result ordering is repeatable.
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

    search = AirfoilSearch(
        database,
    )

    first = [
        r.name
        for r in search.search(
            "naca",
        )
    ]

    second = [
        r.name
        for r in search.search(
            "naca",
        )
    ]

    assert first == second


def test_search_returns_empty_list_object():
    """
    Empty result is a list.
    """

    search = create_search()

    result = search.search(
        "xyz",
    )

    assert result == []

    assert isinstance(
        result,
        list,
    )


def test_search_single_character():
    """
    Single character search.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    assert len(
        search.search(
            "2",
        ),
    ) == 1


def test_search_full_name():
    """
    Exact full name search.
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
        search.search(
            "naca2412",
        )[0]
        is record
    )


def test_search_database_count_unchanged():
    """
    Search never changes database size.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.search(
        "naca",
    )

    assert (
        database.count()
        == before
    )

# ==========================================================
# Sprint 4 - Regression & API Contract Tests
# ==========================================================


def test_search_returns_none_when_no_match():
    """
    No match returns empty list.
    """

    database = AirfoilDatabase()

    search = AirfoilSearch(
        database,
    )

    results = search.search(
        "missing",
    )

    assert results == []


def test_search_returns_new_empty_list():
    """
    Empty results are new lists.
    """

    search = create_search()

    first = search.search(
        "missing",
    )

    second = search.search(
        "missing",
    )

    assert first is not second


def test_search_result_type():
    """
    Result is a list.
    """

    search = create_search()

    assert type(
        search.search(
            "abc",
        )
    ) is list


def test_search_database_reference_preserved():
    """
    Database reference is unchanged.
    """

    database = AirfoilDatabase()

    search = AirfoilSearch(
        database,
    )

    search.search(
        "",
    )

    assert (
        search.database
        is database
    )


def test_search_after_database_clear():
    """
    Search after clear.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    database.clear()

    assert search.search(
        "naca",
    ) == []


def test_search_result_names():
    """
    Returned names are correct.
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

    search = AirfoilSearch(
        database,
    )

    results = search.search(
        "2412",
    )

    assert [
        record.name
        for record in results
    ] == [
        "naca2412",
    ]


def test_search_full_database():
    """
    Empty keyword returns every record.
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
        search.search(
            "",
        ),
    ) == database.count()


def test_search_result_filename():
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
        search.search(
            "2412",
        )[0].filename
        == record.filename
    )


def test_search_multiple_calls_same_count():
    """
    Multiple searches return same count.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    search = AirfoilSearch(
        database,
    )

    first = len(
        search.search(
            "naca",
        ),
    )

    second = len(
        search.search(
            "naca",
        ),
    )

    assert first == second


def test_search_keeps_database_size():
    """
    Search never changes database size.
    """

    database = AirfoilDatabase()

    database.add(
        create_record(),
    )

    before = database.count()

    search = AirfoilSearch(
        database,
    )

    search.search(
        "naca",
    )

    after = database.count()

    assert before == after