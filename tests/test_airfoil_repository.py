"""
Tests for AirfoilRepository.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.airfoil.metadata import (
    AirfoilRecord,
)
from cfdlab.airfoil.repository import (
    AirfoilRepository,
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


# ==========================================================
# Sprint 1 - Happy Path Tests
# ==========================================================


def test_repository_initially_empty():
    """
    Empty repository.
    """

    repo = AirfoilRepository()

    assert repo.count() == 0


def test_repository_clear():
    """
    Clear repository.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    repo.clear()

    assert repo.count() == 0


def test_repository_exists():
    """
    Repository exists.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert repo.exists(
        "naca2412",
    )


def test_repository_get():
    """
    Get record.
    """

    repo = AirfoilRepository()

    record = create_record()

    repo.database.add(
        record,
    )

    assert (
        repo.get(
            "naca2412",
        )
        is record
    )


def test_repository_list():
    """
    List names.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert repo.list() == [
        "naca2412",
    ]


def test_repository_count():
    """
    Count records.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert repo.count() == 1


def test_repository_multiple_records():
    """
    Multiple records.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(
            "naca2412",
        ),
    )

    repo.database.add(
        create_record(
            "rae2822",
        ),
    )

    assert repo.count() == 2


def test_repository_clear_empty():
    """
    Clear empty repository.
    """

    repo = AirfoilRepository()

    repo.clear()

    assert repo.count() == 0


def test_repository_list_empty():
    """
    Empty list.
    """

    repo = AirfoilRepository()

    assert repo.list() == []


def test_repository_database_type():
    """
    Repository owns a database.
    """

    repo = AirfoilRepository()

    assert hasattr(
        repo,
        "database",
    )

# ==========================================================
# Sprint 2 - Invalid Input Tests
# ==========================================================


def test_repository_get_missing():
    """
    Missing record raises KeyError.
    """

    repo = AirfoilRepository()

    with pytest.raises(
        KeyError,
    ):
        repo.get(
            "missing",
        )


def test_repository_exists_empty():
    """
    Exists returns False.
    """

    repo = AirfoilRepository()

    assert (
        repo.exists(
            "missing",
        )
        is False
    )


def test_repository_get_case_insensitive():
    """
    Lookup ignores case.
    """

    repo = AirfoilRepository()

    record = create_record()

    repo.database.add(
        record,
    )

    assert (
        repo.get(
            "NACA2412",
        )
        is record
    )


def test_repository_exists_case_insensitive():
    """
    Exists ignores case.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert repo.exists(
        "NaCa2412",
    )


def test_repository_get_ignores_whitespace():
    """
    Lookup ignores whitespace.
    """

    repo = AirfoilRepository()

    record = create_record()

    repo.database.add(
        record,
    )

    assert (
        repo.get(
            "  naca2412  ",
        )
        is record
    )


def test_repository_clear_repeatability():
    """
    clear is idempotent.
    """

    repo = AirfoilRepository()

    repo.clear()

    repo.clear()

    assert repo.count() == 0


def test_repository_list_sorted():
    """
    Names are sorted.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(
            "rae2822",
        ),
    )

    repo.database.add(
        create_record(
            "naca2412",
        ),
    )

    assert repo.list() == [
        "naca2412",
        "rae2822",
    ]


def test_repository_count_after_clear():
    """
    Count is zero after clear.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    repo.clear()

    assert repo.count() == 0


def test_repository_clear_preserves_object():
    """
    Repository object is unchanged.
    """

    repo = AirfoilRepository()

    identity = id(
        repo,
    )

    repo.clear()

    assert id(
        repo,
    ) == identity


def test_repository_database_not_none():
    """
    Database always exists.
    """

    repo = AirfoilRepository()

    assert (
        repo.database
        is not None
    )

# ==========================================================
# Sprint 3 - Property & Consistency Tests
# ==========================================================


def test_repository_get_returns_same_object():
    """
    get returns original object.
    """

    repo = AirfoilRepository()

    record = create_record()

    repo.database.add(
        record,
    )

    assert (
        repo.get(
            "naca2412",
        )
        is record
    )


def test_repository_multiple_records_exist():
    """
    All records exist.
    """

    repo = AirfoilRepository()

    names = [
        "naca2412",
        "rae2822",
        "fx63137",
    ]

    for name in names:

        repo.database.add(
            create_record(
                name,
            ),
        )

    for name in names:

        assert repo.exists(
            name,
        )


def test_repository_count_matches_database():
    """
    Count matches database.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert (
        repo.count()
        == repo.database.count()
    )


def test_repository_list_matches_database():
    """
    List matches database.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert (
        repo.list()
        == repo.database.list()
    )


def test_repository_get_preserves_record():
    """
    Record is unchanged.
    """

    repo = AirfoilRepository()

    record = create_record()

    original_name = record.name

    repo.database.add(
        record,
    )

    repo.get(
        "naca2412",
    )

    assert (
        record.name
        == original_name
    )


def test_repository_clear_preserves_database():
    """
    Database object is preserved.
    """

    repo = AirfoilRepository()

    database = repo.database

    repo.clear()

    assert (
        repo.database
        is database
    )


def test_repository_exists_after_clear():
    """
    No records after clear.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    repo.clear()

    assert (
        repo.exists(
            "naca2412",
        )
        is False
    )


def test_repository_list_after_clear():
    """
    Empty list after clear.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    repo.clear()

    assert repo.list() == []


def test_repository_get_repeatability():
    """
    Repeated get returns same object.
    """

    repo = AirfoilRepository()

    record = create_record()

    repo.database.add(
        record,
    )

    first = repo.get(
        "naca2412",
    )

    second = repo.get(
        "naca2412",
    )

    assert first is second


def test_repository_exists_repeatability():
    """
    exists is repeatable.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert (
        repo.exists(
            "naca2412",
        )
        == repo.exists(
            "naca2412",
        )
    )

# ==========================================================
# Sprint 4 - Regression & API Contract Tests
# ==========================================================


def test_repository_count_repeatability():
    """
    count is repeatable.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert (
        repo.count()
        == repo.count()
    )


def test_repository_list_repeatability():
    """
    list is repeatable.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    first = repo.list()

    second = repo.list()

    assert first == second


def test_repository_clear_returns_none():
    """
    clear returns None.
    """

    repo = AirfoilRepository()

    result = repo.clear()

    assert result is None


def test_repository_database_identity():
    """
    Database identity is preserved.
    """

    repo = AirfoilRepository()

    identity = id(
        repo.database,
    )

    repo.clear()

    assert (
        id(
            repo.database,
        )
        == identity
    )


def test_repository_get_after_multiple_adds():
    """
    Retrieve correct record.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(
            "naca2412",
        ),
    )

    repo.database.add(
        create_record(
            "rae2822",
        ),
    )

    assert (
        repo.get(
            "rae2822",
        ).name
        == "rae2822"
    )


def test_repository_clear_twice():
    """
    clear is idempotent.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    repo.clear()

    repo.clear()

    assert repo.count() == 0


def test_repository_exists_after_add():
    """
    Added record exists.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert repo.exists(
        "naca2412",
    )


def test_repository_get_filename():
    """
    Filename is preserved.
    """

    repo = AirfoilRepository()

    record = create_record()

    repo.database.add(
        record,
    )

    assert (
        repo.get(
            "naca2412",
        ).filename
        == record.filename
    )


def test_repository_empty_after_clear():
    """
    Repository is empty after clear.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    repo.clear()

    assert repo.list() == []


def test_repository_single_record_list():
    """
    Single record list.
    """

    repo = AirfoilRepository()

    repo.database.add(
        create_record(),
    )

    assert repo.list() == [
        "naca2412",
    ]