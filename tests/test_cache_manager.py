"""
Tests for CacheManager.
"""

from pathlib import Path

from cfdlab.airfoil.cache import CacheManager


# ==========================================================
# Sprint 1 - Constructor Tests
# ==========================================================


def test_manager_creation():
    manager = CacheManager()

    assert manager is not None


def test_manager_type():
    manager = CacheManager()

    assert isinstance(
        manager,
        CacheManager,
    )


def test_manager_root_type():
    manager = CacheManager()

    assert isinstance(
        manager.root,
        Path,
    )


def test_manager_root_exists(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert manager.root.exists()


def test_manager_root_directory(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert manager.root.is_dir()


def test_manager_root_identity(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    root = manager.root

    assert manager.root is root


def test_manager_repeatability(
    tmp_path,
):
    CacheManager(tmp_path)

    CacheManager(tmp_path)


def test_manager_multiple_instances(
    tmp_path,
):
    a = CacheManager(tmp_path)

    b = CacheManager(tmp_path)

    assert a is not b


def test_manager_path_preserved(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert manager.root == tmp_path


def test_manager_docstring():
    assert CacheManager.__doc__ is not None

# ==========================================================
# Sprint 2 - Provider Paths
# ==========================================================


def test_provider_path_type(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert isinstance(
        manager.provider_path("uiuc"),
        Path,
    )


def test_provider_path_exists(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert manager.provider_path(
        "uiuc"
    ).exists()


def test_provider_path_directory(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert manager.provider_path(
        "uiuc"
    ).is_dir()


def test_provider_path_name(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert (
        manager.provider_path("uiuc").name
        == "uiuc"
    )


def test_metadata_path_name(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert (
        manager.metadata_path("uiuc").name
        == "metadata.json"
    )


def test_metadata_parent(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert (
        manager.metadata_path("uiuc").parent
        == manager.provider_path("uiuc")
    )


def test_file_path_name(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert (
        manager.file_path(
            "uiuc",
            "naca0012.dat",
        ).name
        == "naca0012.dat"
    )


def test_file_path_parent(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert (
        manager.file_path(
            "uiuc",
            "naca0012.dat",
        ).parent
        == manager.provider_path("uiuc")
    )


def test_provider_path_repeatability(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert (
        manager.provider_path("uiuc")
        == manager.provider_path("uiuc")
    )


def test_file_path_type(
    tmp_path,
):
    manager = CacheManager(tmp_path)

    assert isinstance(
        manager.file_path(
            "uiuc",
            "a.dat",
        ),
        Path,
    )

# ==========================================================
# Sprint 3 - Metadata Creation
# ==========================================================

import json


def test_create_metadata_returns_dict(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    assert isinstance(metadata, dict)


def test_create_metadata_schema(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    assert metadata["schema"] == 1


def test_create_metadata_provider(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    assert metadata["provider"] == "uiuc"


def test_create_metadata_updated_none(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    assert metadata["updated"] is None


def test_create_metadata_files_empty(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    assert metadata["files"] == {}


def test_create_metadata_file_exists(tmp_path):
    manager = CacheManager(tmp_path)

    manager.create_metadata("uiuc")

    assert manager.metadata_path("uiuc").exists()


def test_create_metadata_json_valid(tmp_path):
    manager = CacheManager(tmp_path)

    manager.create_metadata("uiuc")

    data = json.loads(
        manager.metadata_path("uiuc").read_text()
    )

    assert data["provider"] == "uiuc"


def test_create_metadata_repeatability(tmp_path):
    manager = CacheManager(tmp_path)

    a = manager.create_metadata("uiuc")

    b = manager.create_metadata("uiuc")

    assert a == b


def test_create_metadata_preserves_schema(tmp_path):
    manager = CacheManager(tmp_path)

    manager.create_metadata("uiuc")

    data = json.loads(
        manager.metadata_path("uiuc").read_text()
    )

    assert data["schema"] == 1


def test_create_metadata_path(tmp_path):
    manager = CacheManager(tmp_path)

    manager.create_metadata("uiuc")

    assert (
        manager.metadata_path("uiuc").name
        == "metadata.json"
    )

# ==========================================================
# Sprint 4 - Metadata Loading
# ==========================================================


def test_load_metadata_returns_dict(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.load_metadata("uiuc")

    assert isinstance(metadata, dict)


def test_load_metadata_creates_if_missing(tmp_path):
    manager = CacheManager(tmp_path)

    manager.load_metadata("uiuc")

    assert manager.metadata_path("uiuc").exists()


def test_load_metadata_provider(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.load_metadata("uiuc")

    assert metadata["provider"] == "uiuc"


def test_load_metadata_schema(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.load_metadata("uiuc")

    assert (
        metadata["schema"]
        == manager.SCHEMA_VERSION
    )


def test_load_metadata_repeatability(tmp_path):
    manager = CacheManager(tmp_path)

    a = manager.load_metadata("uiuc")

    b = manager.load_metadata("uiuc")

    assert a == b


def test_load_metadata_files(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.load_metadata("uiuc")

    assert metadata["files"] == {}


def test_load_metadata_updated(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.load_metadata("uiuc")

    assert metadata["updated"] is None


def test_load_metadata_existing(tmp_path):
    manager = CacheManager(tmp_path)

    manager.create_metadata("uiuc")

    metadata = manager.load_metadata("uiuc")

    assert metadata["provider"] == "uiuc"


def test_load_metadata_path_exists(tmp_path):
    manager = CacheManager(tmp_path)

    manager.load_metadata("uiuc")

    assert manager.metadata_path("uiuc").exists()


def test_load_metadata_identity(tmp_path):
    manager = CacheManager(tmp_path)

    a = manager.load_metadata("uiuc")

    b = manager.load_metadata("uiuc")

    assert a == b

# ==========================================================
# Sprint 5 - Metadata Saving
# ==========================================================

def test_save_metadata_returns_path(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    result = manager.save_metadata(
        "uiuc",
        metadata,
    )

    assert result == manager.metadata_path("uiuc")


def test_save_metadata_returns_path_type(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    result = manager.save_metadata(
        "uiuc",
        metadata,
    )

    assert isinstance(result, Path)


def test_save_metadata_file_exists(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    assert manager.metadata_path("uiuc").exists()


def test_save_metadata_roundtrip(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")
    metadata["updated"] = "today"

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    loaded = manager.load_metadata("uiuc")

    assert loaded["updated"] == "today"


def test_save_metadata_preserves_provider(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    loaded = manager.load_metadata("uiuc")

    assert loaded["provider"] == "uiuc"


def test_save_metadata_preserves_schema(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    loaded = manager.load_metadata("uiuc")

    assert (
        loaded["schema"]
        == manager.SCHEMA_VERSION
    )


def test_save_metadata_repeatability(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    loaded = manager.load_metadata("uiuc")

    assert loaded == metadata


def test_save_metadata_updates_files(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    metadata["files"]["a.dat"] = {}

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    loaded = manager.load_metadata("uiuc")

    assert "a.dat" in loaded["files"]


def test_save_metadata_overwrite(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")
    metadata["updated"] = "one"

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    metadata["updated"] = "two"

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    loaded = manager.load_metadata("uiuc")

    assert loaded["updated"] == "two"


def test_save_metadata_json_valid(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.create_metadata("uiuc")

    manager.save_metadata(
        "uiuc",
        metadata,
    )

    loaded = manager.load_metadata("uiuc")

    assert isinstance(loaded, dict)

# ==========================================================
# Sprint 6 - File Registry
# ==========================================================


def test_register_file_returns_dict(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert isinstance(metadata, dict)


def test_register_file_exists(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert "naca0012.dat" in metadata["files"]


def test_register_file_cached(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert (
        metadata["files"]["naca0012.dat"]["cached"]
        is True
    )


def test_register_file_size_default(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert (
        metadata["files"]["naca0012.dat"]["size"]
        is None
    )


def test_register_file_sha256_default(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert (
        metadata["files"]["naca0012.dat"]["sha256"]
        is None
    )


def test_register_file_downloaded_default(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert (
        metadata["files"]["naca0012.dat"]["downloaded"]
        is None
    )


def test_register_file_source_url_default(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert (
        metadata["files"]["naca0012.dat"]["source_url"]
        is None
    )


def test_register_file_saved(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    metadata = manager.load_metadata(
        "uiuc",
    )

    assert "naca0012.dat" in metadata["files"]


def test_register_file_repeatability(tmp_path):
    manager = CacheManager(tmp_path)

    a = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    b = manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert a == b


def test_register_multiple_files(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    metadata = manager.register_file(
        "uiuc",
        "naca2412.dat",
    )

    assert len(metadata["files"]) == 2

# ==========================================================
# Sprint 7 - File Lookup
# ==========================================================


def test_is_registered_empty(tmp_path):
    manager = CacheManager(tmp_path)

    assert not manager.is_registered(
        "uiuc",
        "naca0012.dat",
    )


def test_is_registered_after_register(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert manager.is_registered(
        "uiuc",
        "naca0012.dat",
    )


def test_is_registered_missing_file(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert not manager.is_registered(
        "uiuc",
        "naca2412.dat",
    )


def test_is_registered_return_type(tmp_path):
    manager = CacheManager(tmp_path)

    assert isinstance(
        manager.is_registered(
            "uiuc",
            "naca0012.dat",
        ),
        bool,
    )


def test_is_registered_repeatability(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "naca0012.dat",
    )

    assert (
        manager.is_registered(
            "uiuc",
            "naca0012.dat",
        )
        ==
        manager.is_registered(
            "uiuc",
            "naca0012.dat",
        )
    )


def test_is_registered_multiple_files(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.register_file(
        "uiuc",
        "b.dat",
    )

    assert manager.is_registered(
        "uiuc",
        "b.dat",
    )


def test_is_registered_other_provider(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    assert not manager.is_registered(
        "nasa",
        "a.dat",
    )


def test_is_registered_case_sensitive(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "NACA0012.dat",
    )

    assert not manager.is_registered(
        "uiuc",
        "naca0012.dat",
    )


def test_is_registered_after_multiple_registers(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.register_file(
        "uiuc",
        "b.dat",
    )

    manager.register_file(
        "uiuc",
        "c.dat",
    )

    assert manager.is_registered(
        "uiuc",
        "c.dat",
    )


def test_is_registered_provider_independent(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "shared.dat",
    )

    manager.register_file(
        "nasa",
        "shared.dat",
    )

    assert manager.is_registered(
        "uiuc",
        "shared.dat",
    )

    assert manager.is_registered(
        "nasa",
        "shared.dat",
    )

# ==========================================================
# Sprint 8 - File Unregistration
# ==========================================================


def test_unregister_existing_file(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.unregister_file(
        "uiuc",
        "a.dat",
    )

    assert not manager.is_registered(
        "uiuc",
        "a.dat",
    )


def test_unregister_missing_file(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.unregister_file(
        "uiuc",
        "missing.dat",
    )

    assert metadata["files"] == {}


def test_unregister_returns_dict(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.unregister_file(
        "uiuc",
        "a.dat",
    )

    assert isinstance(
        metadata,
        dict,
    )


def test_unregister_repeatability(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.unregister_file(
        "uiuc",
        "a.dat",
    )

    metadata = manager.unregister_file(
        "uiuc",
        "a.dat",
    )

    assert metadata["files"] == {}


def test_unregister_only_target_file(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.register_file(
        "uiuc",
        "b.dat",
    )

    manager.unregister_file(
        "uiuc",
        "a.dat",
    )

    assert manager.is_registered(
        "uiuc",
        "b.dat",
    )


def test_unregister_keeps_provider(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    metadata = manager.unregister_file(
        "uiuc",
        "a.dat",
    )

    assert metadata["provider"] == "uiuc"


def test_unregister_keeps_schema(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    metadata = manager.unregister_file(
        "uiuc",
        "a.dat",
    )

    assert (
        metadata["schema"]
        == manager.SCHEMA_VERSION
    )


def test_unregister_other_provider(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "shared.dat",
    )

    manager.register_file(
        "nasa",
        "shared.dat",
    )

    manager.unregister_file(
        "uiuc",
        "shared.dat",
    )

    assert manager.is_registered(
        "nasa",
        "shared.dat",
    )


def test_unregister_last_file(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "last.dat",
    )

    metadata = manager.unregister_file(
        "uiuc",
        "last.dat",
    )

    assert len(
        metadata["files"]
    ) == 0


def test_unregister_multiple_files(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.register_file(
        "uiuc",
        "b.dat",
    )

    manager.register_file(
        "uiuc",
        "c.dat",
    )

    manager.unregister_file(
        "uiuc",
        "b.dat",
    )

    metadata = manager.load_metadata(
        "uiuc",
    )

    assert len(
        metadata["files"]
    ) == 2

# ==========================================================
# Sprint 9 - Rich Registration
# ==========================================================


def test_register_file_size(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "a.dat",
        size=123,
    )

    assert metadata["files"]["a.dat"]["size"] == 123


def test_register_file_sha256(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "a.dat",
        sha256="abc123",
    )

    assert metadata["files"]["a.dat"]["sha256"] == "abc123"


def test_register_file_source_url(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "a.dat",
        source_url="https://example.com/a.dat",
    )

    assert (
        metadata["files"]["a.dat"]["source_url"]
        == "https://example.com/a.dat"
    )


def test_register_file_downloaded(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "a.dat",
        downloaded="2026-07-15T12:00:00Z",
    )

    assert (
        metadata["files"]["a.dat"]["downloaded"]
        == "2026-07-15T12:00:00Z"
    )


def test_register_file_all_metadata(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "a.dat",
        size=100,
        sha256="hash",
        source_url="https://example.com/a.dat",
        downloaded="now",
    )

    record = metadata["files"]["a.dat"]

    assert record["size"] == 100
    assert record["sha256"] == "hash"
    assert record["source_url"] == "https://example.com/a.dat"
    assert record["downloaded"] == "now"


def test_register_file_defaults_preserved(tmp_path):
    manager = CacheManager(tmp_path)

    metadata = manager.register_file(
        "uiuc",
        "a.dat",
    )

    record = metadata["files"]["a.dat"]

    assert record["size"] is None
    assert record["sha256"] is None
    assert record["source_url"] is None
    assert record["downloaded"] is None


def test_register_file_overwrite_metadata(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
        size=10,
    )

    metadata = manager.register_file(
        "uiuc",
        "a.dat",
        size=20,
    )

    assert metadata["files"]["a.dat"]["size"] == 20


def test_register_file_persists_metadata(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
        sha256="xyz",
    )

    loaded = manager.load_metadata("uiuc")

    assert (
        loaded["files"]["a.dat"]["sha256"]
        == "xyz"
    )


def test_register_file_source_url_roundtrip(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
        source_url="https://example.com",
    )

    loaded = manager.load_metadata("uiuc")

    assert (
        loaded["files"]["a.dat"]["source_url"]
        == "https://example.com"
    )


def test_register_file_downloaded_roundtrip(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
        downloaded="today",
    )

    loaded = manager.load_metadata("uiuc")

    assert (
        loaded["files"]["a.dat"]["downloaded"]
        == "today"
    )

# ==========================================================
# Sprint 10 - Statistics
# ==========================================================


def test_file_count_empty(tmp_path):
    manager = CacheManager(tmp_path)

    assert manager.file_count("uiuc") == 0


def test_file_count_one(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    assert manager.file_count("uiuc") == 1


def test_file_count_two(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.register_file(
        "uiuc",
        "b.dat",
    )

    assert manager.file_count("uiuc") == 2


def test_file_count_after_unregister(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.unregister_file(
        "uiuc",
        "a.dat",
    )

    assert manager.file_count("uiuc") == 0


def test_file_count_other_provider(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    manager.register_file(
        "nasa",
        "b.dat",
    )

    assert manager.file_count("uiuc") == 1
    assert manager.file_count("nasa") == 1


def test_file_count_return_type(tmp_path):
    manager = CacheManager(tmp_path)

    assert isinstance(
        manager.file_count("uiuc"),
        int,
    )


def test_file_count_repeatability(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
    )

    assert (
        manager.file_count("uiuc")
        ==
        manager.file_count("uiuc")
    )


def test_file_count_multiple_files(tmp_path):
    manager = CacheManager(tmp_path)

    for i in range(5):
        manager.register_file(
            "uiuc",
            f"{i}.dat",
        )

    assert manager.file_count("uiuc") == 5


def test_file_count_provider_independent(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "shared.dat",
    )

    manager.register_file(
        "g2aero",
        "shared.dat",
    )

    assert manager.file_count("uiuc") == 1
    assert manager.file_count("g2aero") == 1


def test_file_count_after_overwrite(tmp_path):
    manager = CacheManager(tmp_path)

    manager.register_file(
        "uiuc",
        "a.dat",
        size=10,
    )

    manager.register_file(
        "uiuc",
        "a.dat",
        size=20,
    )

    assert manager.file_count("uiuc") == 1