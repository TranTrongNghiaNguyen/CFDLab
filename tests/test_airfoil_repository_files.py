"""
Integration tests for AirfoilRepository.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from cfdlab.airfoil.repository import (
    AirfoilRepository,
)


def create_dat_file(
    directory: Path,
    name: str = "naca2412",
) -> Path:
    """
    Create a minimal DAT file.
    """

    filename = directory / f"{name}.dat"

    filename.write_text(
        "\n".join(
            [
                name,
                "1.0 0.0",
                "0.0 0.1",
                "1.0 0.0",
            ]
        ),
        encoding="utf-8",
    )

    return filename


# ==========================================================
# Sprint 1 - File Loading Tests
# ==========================================================


def test_load_single_file(
    tmp_path,
):
    """
    Load one DAT file.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    assert repo.count() == 1


def test_load_single_file_exists(
    tmp_path,
):
    """
    Loaded file exists.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    assert repo.exists(
        "naca2412",
    )


def test_load_single_file_get(
    tmp_path,
):
    """
    Retrieve loaded record.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    record = repo.get(
        "naca2412",
    )

    assert record.filename == filename


def test_load_directory_one_file(
    tmp_path,
):
    """
    Load directory with one file.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    count = repo.load_directory(
        tmp_path,
    )

    assert count == 1


def test_load_directory_two_files(
    tmp_path,
):
    """
    Load two DAT files.
    """

    create_dat_file(
        tmp_path,
        "naca0012",
    )

    create_dat_file(
        tmp_path,
        "naca2412",
    )

    repo = AirfoilRepository()

    count = repo.load_directory(
        tmp_path,
    )

    assert count == 2


def test_load_directory_count(
    tmp_path,
):
    """
    Repository count after loading.
    """

    create_dat_file(
        tmp_path,
        "naca0012",
    )

    create_dat_file(
        tmp_path,
        "naca2412",
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    assert repo.count() == 2


def test_load_directory_list(
    tmp_path,
):
    """
    Loaded names.
    """

    create_dat_file(
        tmp_path,
        "naca0012",
    )

    create_dat_file(
        tmp_path,
        "naca2412",
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    assert repo.list() == [
        "naca0012",
        "naca2412",
    ]


def test_load_directory_returns_int(
    tmp_path,
):
    """
    Return loaded count.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    result = repo.load_directory(
        tmp_path,
    )

    assert isinstance(
        result,
        int,
    )


def test_load_file_case_insensitive(
    tmp_path,
):
    """
    Lookup ignores case.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    assert repo.exists(
        "NACA2412",
    )


def test_load_directory_empty(
    tmp_path,
):
    """
    Empty directory.
    """

    repo = AirfoilRepository()

    count = repo.load_directory(
        tmp_path,
    )

    assert count == 0

# ==========================================================
# Sprint 2 - Repository File Integration Tests
# ==========================================================


def test_load_file_returns_none(
    tmp_path,
):
    """
    load_file returns None.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    result = repo.load_file(
        filename,
    )

    assert result is None


def test_load_file_count(
    tmp_path,
):
    """
    Loading one file increases count.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    assert repo.count() == 1


def test_load_file_preserves_filename(
    tmp_path,
):
    """
    Filename is preserved.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    assert (
        repo.get(
            "naca2412",
        ).filename
        == filename
    )


def test_load_directory_repeatability(
    tmp_path,
):
    """
    Loading once gives consistent count.
    """

    create_dat_file(
        tmp_path,
        "naca0012",
    )

    create_dat_file(
        tmp_path,
        "naca2412",
    )

    repo = AirfoilRepository()

    count = repo.load_directory(
        tmp_path,
    )

    assert count == repo.count()


def test_load_directory_preserves_repository(
    tmp_path,
):
    """
    Repository object is preserved.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    identity = id(
        repo,
    )

    repo.load_directory(
        tmp_path,
    )

    assert id(
        repo,
    ) == identity


def test_load_directory_get_record(
    tmp_path,
):
    """
    Loaded record is retrievable.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    assert (
        repo.get(
            "naca2412",
        ).name
        == "naca2412"
    )


def test_load_directory_exists(
    tmp_path,
):
    """
    Loaded record exists.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    assert repo.exists(
        "naca2412",
    )


def test_load_directory_sorted_names(
    tmp_path,
):
    """
    Loaded names are sorted.
    """

    create_dat_file(
        tmp_path,
        "rae2822",
    )

    create_dat_file(
        tmp_path,
        "naca0012",
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    assert repo.list() == [
        "naca0012",
        "rae2822",
    ]


def test_load_directory_clear(
    tmp_path,
):
    """
    Repository can be cleared.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    repo.clear()

    assert repo.count() == 0


def test_load_directory_multiple_exists(
    tmp_path,
):
    """
    Multiple loaded records exist.
    """

    names = [
        "naca0012",
        "naca2412",
        "rae2822",
    ]

    for name in names:

        create_dat_file(
            tmp_path,
            name,
        )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    for name in names:

        assert repo.exists(
            name,
        )

# ==========================================================
# Sprint 3 - Repository File Robustness Tests
# ==========================================================


def test_load_file_twice_overwrite(
    tmp_path,
):
    """
    Overwrite existing record.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    repo.load_file(
        filename,
        overwrite=True,
    )

    assert repo.count() == 1


def test_load_file_twice_without_overwrite(
    tmp_path,
):
    """
    Duplicate file raises ValueError.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    with pytest.raises(
        ValueError,
    ):
        repo.load_file(
            filename,
        )


def test_load_directory_duplicate_overwrite(
    tmp_path,
):
    """
    Reload directory with overwrite.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    count = repo.load_directory(
        tmp_path,
        overwrite=True,
    )

    assert count == 1


def test_load_directory_duplicate_without_overwrite(
    tmp_path,
):
    """
    Reload directory raises ValueError.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    with pytest.raises(
        ValueError,
    ):
        repo.load_directory(
            tmp_path,
        )


def test_load_directory_after_clear(
    tmp_path,
):
    """
    Reload after clear.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    repo.clear()

    repo.load_directory(
        tmp_path,
    )

    assert repo.count() == 1


def test_load_file_then_directory(
    tmp_path,
):
    """
    Mixed loading.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_file(
        filename,
    )

    with pytest.raises(
        ValueError,
    ):
        repo.load_directory(
            tmp_path,
        )


def test_load_directory_preserves_filename(
    tmp_path,
):
    """
    Filename stored correctly.
    """

    filename = create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    assert (
        repo.get(
            "naca2412",
        ).filename
        == filename
    )


def test_load_directory_list_repeatability(
    tmp_path,
):
    """
    list is repeatable.
    """

    create_dat_file(
        tmp_path,
    )

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    first = repo.list()

    second = repo.list()

    assert first == second


def test_load_empty_directory_list(
    tmp_path,
):
    """
    Empty directory gives empty list.
    """

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    assert repo.list() == []


def test_load_empty_directory_exists(
    tmp_path,
):
    """
    Empty directory contains nothing.
    """

    repo = AirfoilRepository()

    repo.load_directory(
        tmp_path,
    )

    assert (
        repo.exists(
            "naca2412",
        )
        is False
    )