"""
Tests for AirfoilDatabase.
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


def test_database_initially_empty():
    """
    Empty database.
    """

    db = AirfoilDatabase()

    assert db.count() == 0


def test_add_record():
    """
    Add one record.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert db.count() == 1


def test_exists():
    """
    Record exists.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert db.exists(
        "naca2412",
    )


def test_get_record():
    """
    Retrieve record.
    """

    db = AirfoilDatabase()

    record = create_record()

    db.add(
        record,
    )

    assert (
        db.get(
            "naca2412",
        )
        is record
    )


def test_list_names():
    """
    List record names.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert db.list() == [
        "naca2412",
    ]


def test_clear_database():
    """
    Remove all records.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    db.clear()

    assert db.count() == 0


def test_len():
    """
    len(database).
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert len(
        db,
    ) == 1


def test_remove_record():
    """
    Remove record.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    db.remove(
        "naca2412",
    )

    assert db.count() == 0


def test_remove_returns_record():
    """
    remove returns removed record.
    """

    db = AirfoilDatabase()

    record = create_record()

    db.add(
        record,
    )

    removed = db.remove(
        "naca2412",
    )

    assert removed is record


def test_count_matches_len():
    """
    count equals len.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert db.count() == len(
        db,
    )

# ==========================================================
# Sprint 2 - Invalid Input Tests
# ==========================================================


def test_add_duplicate_without_overwrite():
    """
    Duplicate record raises ValueError.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    with pytest.raises(
        ValueError,
    ):
        db.add(
            create_record(),
        )


def test_add_duplicate_with_overwrite():
    """
    Duplicate record can be overwritten.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    db.add(
        create_record(),
        overwrite=True,
    )

    assert db.count() == 1


def test_get_missing_record():
    """
    Missing record raises KeyError.
    """

    db = AirfoilDatabase()

    with pytest.raises(
        KeyError,
    ):
        db.get(
            "missing",
        )


def test_remove_missing_record():
    """
    Removing missing record raises KeyError.
    """

    db = AirfoilDatabase()

    with pytest.raises(
        KeyError,
    ):
        db.remove(
            "missing",
        )


def test_exists_empty_database():
    """
    Exists returns False.
    """

    db = AirfoilDatabase()

    assert (
        db.exists(
            "naca2412",
        )
        is False
    )


def test_get_case_insensitive():
    """
    Lookup ignores case.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert (
        db.get(
            "NACA2412",
        ).name
        == "naca2412"
    )


def test_exists_case_insensitive():
    """
    Exists ignores case.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert db.exists(
        "NaCa2412",
    )


def test_get_ignores_whitespace():
    """
    Lookup ignores whitespace.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert (
        db.get(
            "  naca2412  ",
        ).name
        == "naca2412"
    )


def test_remove_case_insensitive():
    """
    Remove ignores case.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    db.remove(
        "NACA2412",
    )

    assert db.count() == 0


def test_clear_empty_database():
    """
    Clearing empty database is safe.
    """

    db = AirfoilDatabase()

    db.clear()

    assert db.count() == 0

# ==========================================================
# Sprint 3 - Property & Consistency Tests
# ==========================================================


def test_add_preserves_record():
    """
    Database does not modify record.
    """

    db = AirfoilDatabase()

    record = create_record()

    original_name = record.name
    original_filename = record.filename

    db.add(
        record,
    )

    assert record.name == original_name

    assert (
        record.filename
        == original_filename
    )


def test_get_returns_same_object():
    """
    get returns original object.
    """

    db = AirfoilDatabase()

    record = create_record()

    db.add(
        record,
    )

    assert (
        db.get(
            "naca2412",
        )
        is record
    )


def test_list_sorted():
    """
    list returns sorted names.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(
            "rae2822",
        ),
    )

    db.add(
        create_record(
            "naca2412",
        ),
    )

    assert db.list() == [
        "naca2412",
        "rae2822",
    ]


def test_clear_preserves_database_object():
    """
    clear does not replace database.
    """

    db = AirfoilDatabase()

    identity = id(
        db,
    )

    db.clear()

    assert id(
        db,
    ) == identity


def test_remove_decreases_count():
    """
    Removing record decreases count.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    before = db.count()

    db.remove(
        "naca2412",
    )

    assert (
        db.count()
        == before - 1
    )


def test_add_increases_count():
    """
    Adding record increases count.
    """

    db = AirfoilDatabase()

    before = db.count()

    db.add(
        create_record(),
    )

    assert (
        db.count()
        == before + 1
    )


def test_exists_after_remove():
    """
    Removed record no longer exists.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    db.remove(
        "naca2412",
    )

    assert (
        db.exists(
            "naca2412",
        )
        is False
    )


def test_len_after_clear():
    """
    len is zero after clear.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    db.clear()

    assert len(
        db,
    ) == 0


def test_multiple_records_count():
    """
    Count multiple records.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(
            "naca2412",
        ),
    )

    db.add(
        create_record(
            "rae2822",
        ),
    )

    db.add(
        create_record(
            "fx63137",
        ),
    )

    assert db.count() == 3


def test_multiple_records_exist():
    """
    All added records exist.
    """

    db = AirfoilDatabase()

    names = [
        "naca2412",
        "rae2822",
        "fx63137",
    ]

    for name in names:

        db.add(
            create_record(
                name,
            ),
        )

    for name in names:

        assert db.exists(
            name,
        )

# ==========================================================
# Sprint 4 - Regression & API Contract Tests
# ==========================================================


def test_add_returns_none():
    """
    add returns None.
    """

    db = AirfoilDatabase()

    result = db.add(
        create_record(),
    )

    assert result is None


def test_clear_returns_none():
    """
    clear returns None.
    """

    db = AirfoilDatabase()

    result = db.clear()

    assert result is None


def test_database_repeatability():
    """
    Repeated operations give same result.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    first = db.list()

    second = db.list()

    assert first == second


def test_count_repeatability():
    """
    count is repeatable.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert db.count() == db.count()


def test_len_matches_internal_storage():
    """
    len matches internal storage.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    assert len(db) == len(
        db._records,
    )


def test_remove_returns_correct_record():
    """
    remove returns requested record.
    """

    db = AirfoilDatabase()

    record = create_record()

    db.add(
        record,
    )

    removed = db.remove(
        "naca2412",
    )

    assert removed.name == record.name


def test_get_after_overwrite():
    """
    get returns latest record.
    """

    db = AirfoilDatabase()

    first = create_record()

    second = create_record()

    second.family = "NACA"

    db.add(
        first,
    )

    db.add(
        second,
        overwrite=True,
    )

    assert (
        db.get(
            "naca2412",
        ).family
        == "NACA"
    )


def test_list_empty_database():
    """
    Empty database returns empty list.
    """

    db = AirfoilDatabase()

    assert db.list() == []


def test_remove_then_add_again():
    """
    Record can be re-added.
    """

    db = AirfoilDatabase()

    record = create_record()

    db.add(
        record,
    )

    db.remove(
        "naca2412",
    )

    db.add(
        record,
    )

    assert db.count() == 1


def test_database_clear_repeatability():
    """
    clear is idempotent.
    """

    db = AirfoilDatabase()

    db.add(
        create_record(),
    )

    db.clear()

    db.clear()

    assert db.count() == 0