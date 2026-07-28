"""
Tests for AirfoilToolsProvider.
"""

from pathlib import Path

from cfdlab.airfoil.providers import (
    AirfoilToolsProvider,
)

# ==========================================================
# Sprint 1 - Constructor Tests
# ==========================================================


def test_provider_creation(
    tmp_path,
):
    provider = AirfoilToolsProvider(
        tmp_path,
    )

    assert provider is not None


def test_provider_root_type(
    tmp_path,
):
    provider = AirfoilToolsProvider(
        tmp_path,
    )

    assert isinstance(
        provider.root,
        Path,
    )


def test_provider_root_exists(
    tmp_path,
):
    provider = AirfoilToolsProvider(
        tmp_path,
    )

    assert provider.root.exists()


def test_provider_root_identity(
    tmp_path,
):
    provider = AirfoilToolsProvider(
        tmp_path,
    )

    root = provider.root

    assert provider.root is root


def test_provider_multiple_instances(
    tmp_path,
):
    a = AirfoilToolsProvider(
        tmp_path,
    )

    b = AirfoilToolsProvider(
        tmp_path,
    )

    assert a is not b


def test_provider_multiple_roots(
    tmp_path,
):
    a = AirfoilToolsProvider(
        tmp_path,
    )

    b = AirfoilToolsProvider(
        tmp_path,
    )

    assert a.root == b.root


def test_provider_root_name(
    tmp_path,
):
    provider = AirfoilToolsProvider(
        tmp_path,
    )

    assert provider.root.name == tmp_path.name


def test_provider_root_is_directory(
    tmp_path,
):
    provider = AirfoilToolsProvider(
        tmp_path,
    )

    assert provider.root.is_dir()


def test_provider_repeatability(
    tmp_path,
):
    AirfoilToolsProvider(
        tmp_path,
    )

    AirfoilToolsProvider(
        tmp_path,
    )


def test_provider_path_preserved(
    tmp_path,
):
    provider = AirfoilToolsProvider(
        tmp_path,
    )

    assert provider.root == tmp_path


def create_dat_file(
    directory,
    name="naca0012.dat",
):
    filename = directory / name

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
# Sprint 2 - File Listing Tests
# ==========================================================


def test_provider_count_empty(
    tmp_path,
):
    provider = AirfoilToolsProvider(tmp_path)

    assert provider.count() == 0


def test_provider_count_one(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.count() == 1


def test_provider_count_two(
    tmp_path,
):
    create_dat_file(tmp_path, "a.dat")
    create_dat_file(tmp_path, "b.dat")

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.count() == 2


def test_provider_list_empty(
    tmp_path,
):
    provider = AirfoilToolsProvider(tmp_path)

    assert provider.list() == []


def test_provider_list_one(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert len(provider.list()) == 1


def test_provider_list_returns_paths(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert isinstance(
        provider.list()[0],
        Path,
    )


def test_provider_list_repeatability(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.list() == provider.list()


def test_provider_count_repeatability(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.count() == provider.count()


def test_provider_list_sorted(
    tmp_path,
):
    create_dat_file(tmp_path, "b.dat")
    create_dat_file(tmp_path, "a.dat")

    provider = AirfoilToolsProvider(tmp_path)

    names = [p.name for p in provider.list()]

    assert names == sorted(names)


def test_provider_ignores_non_dat(
    tmp_path,
):
    (tmp_path / "readme.txt").write_text("hello")

    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.count() == 1

# ==========================================================
# Sprint 3 - Lookup Tests
# ==========================================================


def test_provider_exists_empty(
    tmp_path,
):
    provider = AirfoilToolsProvider(tmp_path)

    assert not provider.exists("naca0012")


def test_provider_exists_after_create(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.exists("naca0012")


def test_provider_exists_case_insensitive(
    tmp_path,
):
    create_dat_file(
        tmp_path,
        "NACA0012.dat",
    )

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.exists("naca0012")


def test_provider_get_existing(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.get("naca0012") is not None


def test_provider_get_missing(
    tmp_path,
):
    provider = AirfoilToolsProvider(tmp_path)

    assert provider.get("missing") is None


def test_provider_get_returns_path(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert isinstance(
        provider.get("naca0012"),
        Path,
    )


def test_provider_get_filename(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.get("naca0012").name
        == "naca0012.dat"
    )


def test_provider_get_repeatability(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.get("naca0012")
        == provider.get("naca0012")
    )


def test_provider_get_case_insensitive(
    tmp_path,
):
    create_dat_file(
        tmp_path,
        "NACA0012.dat",
    )

    provider = AirfoilToolsProvider(tmp_path)

    assert provider.get("naca0012") is not None


def test_provider_exists_repeatability(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.exists("naca0012")
        == provider.exists("naca0012")
    )

# ==========================================================
# Sprint 4 - Record Loading Tests
# ==========================================================


def test_provider_load_record(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    record = provider.load_record("naca0012")

    assert record is not None


def test_provider_record_name(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.load_record("naca0012").name
        == "naca0012"
    )


def test_provider_record_filename(
    tmp_path,
):
    filename = create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.load_record("naca0012").filename
        == filename
    )


def test_provider_missing_record(
    tmp_path,
):
    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.load_record("missing")
        is None
    )


def test_provider_record_repeatability(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    a = provider.load_record("naca0012")

    b = provider.load_record("naca0012")

    assert a.filename == b.filename


def test_provider_record_type(
    tmp_path,
):
    from cfdlab.airfoil.database import AirfoilRecord

    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert isinstance(
        provider.load_record("naca0012"),
        AirfoilRecord,
    )


def test_provider_record_exists(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    record = provider.load_record("naca0012")

    assert record.filename.exists()


def test_provider_record_filename_identity(
    tmp_path,
):
    filename = create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.load_record("naca0012").filename
        == filename
    )


def test_provider_record_preserves_suffix(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.load_record("naca0012").filename.suffix
        == ".dat"
    )


def test_provider_record_stem(
    tmp_path,
):
    create_dat_file(tmp_path)

    provider = AirfoilToolsProvider(tmp_path)

    assert (
        provider.load_record("naca0012").filename.stem
        == "naca0012"
    )