from pathlib import Path

from cfdlab.airfoil.cache import CacheManager
from cfdlab.airfoil.download import DownloadManager
from cfdlab.airfoil.multiprovider import MultiProvider

from cfdlab.airfoil.providers.provider import DatasetProvider
from cfdlab.airfoil.providers.local import LocalFolderProvider

from cfdlab.airfoil.metadata import AirfoilRecord

def create_dat_file(
    folder: Path,
    filename: str = "naca0012.dat",
):
    folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    (folder / filename).write_text(
        "dummy",
    )

def test_creation():
    provider = MultiProvider()

    assert provider is not None


def test_type():
    provider = MultiProvider()

    assert isinstance(
        provider,
        MultiProvider,
    )


def test_cache_type():
    provider = MultiProvider()

    assert isinstance(
        provider.cache,
        CacheManager,
    )


def test_downloader_type():
    provider = MultiProvider()

    assert isinstance(
        provider.downloader,
        DownloadManager,
    )


def test_provider_list_type():
    provider = MultiProvider()

    assert isinstance(
        provider.providers,
        list,
    )


def test_provider_list_empty():
    provider = MultiProvider()

    assert provider.providers == []


def test_repeatability():
    MultiProvider()

    MultiProvider()


def test_multiple_instances():
    a = MultiProvider()

    b = MultiProvider()

    assert a is not b


def test_docstring():
    assert MultiProvider.__doc__ is not None


def test_module():
    provider = MultiProvider()

    assert (
        provider.__class__.__module__
        == "cfdlab.airfoil.multiprovider"
    )


# ==========================================================
# Sprint 2 - Add Provider
# ==========================================================


def test_add_provider(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert len(manager.providers) == 1


def test_add_provider_identity(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.providers[0] is provider


def test_add_two_providers(tmp_path):
    manager = MultiProvider()

    manager.add_provider(
        LocalFolderProvider(tmp_path / "a")
    )

    manager.add_provider(
        LocalFolderProvider(tmp_path / "b")
    )

    assert len(manager.providers) == 2


def test_add_repeatability(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    manager.add_provider(provider)

    assert len(manager.providers) == 2


def test_add_returns_none(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    assert (
        manager.add_provider(provider)
        is None
    )


def test_provider_list_type_after_add(tmp_path):
    manager = MultiProvider()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert isinstance(
        manager.providers,
        list,
    )


def test_first_provider_type(tmp_path):
    manager = MultiProvider()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert isinstance(
        manager.providers[0],
        DatasetProvider,
    )


def test_add_multiple_instances(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    assert manager.providers[0] is p1
    assert manager.providers[1] is p2


def test_add_preserves_order(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    assert manager.providers == [p1, p2]


def test_add_empty_then_one(tmp_path):
    manager = MultiProvider()

    assert len(manager.providers) == 0

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert len(manager.providers) == 1


# ==========================================================
# Sprint 3 - Remove Provider
# ==========================================================


def test_remove_provider(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    manager.remove_provider(provider)

    assert len(manager.providers) == 0


def test_remove_returns_none(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert (
        manager.remove_provider(provider)
        is None
    )


def test_remove_preserves_other(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "a")
    p2 = LocalFolderProvider(tmp_path / "b")

    manager.add_provider(p1)
    manager.add_provider(p2)

    manager.remove_provider(p1)

    assert manager.providers == [p2]


def test_remove_last_provider(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    manager.remove_provider(p)

    assert manager.providers == []


def test_remove_repeatability(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    manager.remove_provider(p)

    manager.add_provider(p)

    assert len(manager.providers) == 1


def test_remove_identity(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    manager.remove_provider(p)

    assert p not in manager.providers


def test_remove_multiple(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")
    p3 = LocalFolderProvider(tmp_path / "3")

    manager.add_provider(p1)
    manager.add_provider(p2)
    manager.add_provider(p3)

    manager.remove_provider(p2)

    assert manager.providers == [p1, p3]


def test_remove_then_add(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    manager.remove_provider(p)

    manager.add_provider(p)

    assert manager.providers == [p]


def test_remove_provider_order(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    manager.remove_provider(p1)

    assert manager.providers[0] is p2


def test_remove_only_target(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    manager.remove_provider(p2)

    assert p1 in manager.providers

# ==========================================================
# Sprint 4 - List Providers
# ==========================================================


def test_list_providers_empty():
    manager = MultiProvider()

    assert manager.list_providers() == ()


def test_list_providers_one(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    assert manager.list_providers() == (p,)


def test_list_providers_two(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    assert manager.list_providers() == (p1, p2)


def test_list_providers_returns_tuple():
    manager = MultiProvider()

    assert isinstance(
        manager.list_providers(),
        tuple,
    )


def test_list_providers_repeatability(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    assert (
        manager.list_providers()
        ==
        manager.list_providers()
    )


def test_list_providers_order(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    providers = manager.list_providers()

    assert providers[0] is p1
    assert providers[1] is p2


def test_list_providers_after_remove(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    manager.remove_provider(p)

    assert manager.list_providers() == ()


def test_list_providers_identity(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    assert manager.list_providers()[0] is p


def test_list_providers_multiple_calls(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    a = manager.list_providers()

    b = manager.list_providers()

    assert a == b


def test_list_providers_length(tmp_path):
    manager = MultiProvider()

    manager.add_provider(
        LocalFolderProvider(tmp_path / "1")
    )

    manager.add_provider(
        LocalFolderProvider(tmp_path / "2")
    )

    assert len(
        manager.list_providers()
    ) == 2

# ==========================================================
# Sprint 5 - Get Provider
# ==========================================================


def test_get_provider_existing(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.get_provider("local") is provider


def test_get_provider_missing():
    manager = MultiProvider()

    assert manager.get_provider("uiuc") is None


def test_get_provider_type(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert isinstance(
        manager.get_provider("local"),
        DatasetProvider,
    )


def test_get_provider_repeatability(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert (
        manager.get_provider("local")
        is
        manager.get_provider("local")
    )


def test_get_provider_identity(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert (
        manager.get_provider("local")
        is provider
    )


def test_get_provider_after_remove(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    manager.remove_provider(provider)

    assert manager.get_provider("local") is None


def test_get_provider_multiple(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    assert manager.get_provider("local") is p1


def test_get_provider_return_none():
    manager = MultiProvider()

    assert manager.get_provider("missing") is None


def test_get_provider_empty():
    manager = MultiProvider()

    assert manager.get_provider("") is None


def test_get_provider_case_sensitive(tmp_path):
    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.get_provider("LOCAL") is None


# ==========================================================
# Sprint 6 - Provider Priority
# ==========================================================


def test_primary_provider_empty():
    manager = MultiProvider()

    assert manager.primary_provider() is None


def test_first_provider_one(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    assert manager.primary_provider() is p


def test_first_provider_two(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    assert manager.primary_provider() is p1


def test_first_provider_after_remove(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "1")
    p2 = LocalFolderProvider(tmp_path / "2")

    manager.add_provider(p1)
    manager.add_provider(p2)

    manager.remove_provider(p1)

    assert manager.primary_provider() is p2


def test_first_provider_repeatability(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    assert (
        manager.primary_provider()
        is
        manager.primary_provider()
    )


def test_first_provider_identity(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    assert manager.primary_provider() is p


def test_first_provider_return_type(tmp_path):
    manager = MultiProvider()

    p = LocalFolderProvider(tmp_path)

    manager.add_provider(p)

    assert isinstance(
        manager.primary_provider(),
        DatasetProvider,
    )


def test_first_provider_after_multiple_add(tmp_path):
    manager = MultiProvider()

    for i in range(3):
        manager.add_provider(
            LocalFolderProvider(tmp_path / str(i))
        )

    providers = manager.list_providers()

    assert manager.primary_provider() is providers[0]


def test_first_provider_preserves_order(tmp_path):
    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "a")
    p2 = LocalFolderProvider(tmp_path / "b")

    manager.add_provider(p1)
    manager.add_provider(p2)

    assert manager.list_providers()[0] is manager.primary_provider()


def test_first_provider_none_type():
    manager = MultiProvider()

    assert manager.primary_provider() is None

# ==========================================================
# Sprint 7 - Local Lookup
# ==========================================================


def test_lookup_provider_empty():
    manager = MultiProvider()

    assert manager.lookup_provider("naca0012") is None


def test_find_provider_existing(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.lookup_provider("naca0012") is provider


def test_find_provider_missing(tmp_path):
    manager = MultiProvider()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert manager.lookup_provider("missing") is None


def test_find_provider_repeatability(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert (
        manager.lookup_provider("naca0012")
        is
        manager.lookup_provider("naca0012")
    )


def test_find_provider_identity(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert (
        manager.lookup_provider("naca0012")
        is provider
    )


def test_find_provider_first_match(tmp_path):
    create_dat_file(tmp_path / "a")

    create_dat_file(tmp_path / "b")

    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "a")
    p2 = LocalFolderProvider(tmp_path / "b")

    manager.add_provider(p1)
    manager.add_provider(p2)

    assert manager.lookup_provider("naca0012") is p1


def test_find_provider_after_remove(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    manager.remove_provider(provider)

    assert manager.lookup_provider("naca0012") is None


def test_find_provider_return_type(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert isinstance(
        manager.lookup_provider("naca0012"),
        DatasetProvider,
    )


def test_find_provider_case_insensitive(tmp_path):
    create_dat_file(
        tmp_path,
        "NACA0012.dat",
    )

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.lookup_provider("naca0012") is provider


def test_find_provider_multiple_calls(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    a = manager.lookup_provider("naca0012")

    b = manager.lookup_provider("naca0012")

    assert a is b

# ==========================================================
# Sprint 8 - Load Record
# ==========================================================


def test_load_record_empty():
    manager = MultiProvider()

    assert manager.load_record("naca0012") is None


def test_load_record_missing(tmp_path):
    manager = MultiProvider()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert manager.load_record("missing") is None


def test_load_record_existing(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    record = manager.load_record("naca0012")

    assert record is not None


def test_load_record_type(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    record = manager.load_record("naca0012")

    assert isinstance(
        record,
        AirfoilRecord,
    )


def test_load_record_name(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    record = manager.load_record("naca0012")

    assert record.name == "naca0012"


def test_load_record_repeatability(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    a = manager.load_record("naca0012")

    b = manager.load_record("naca0012")

    assert a == b


def test_load_record_identity(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert (
        manager.lookup_provider("naca0012")
        is provider
    )


def test_load_record_first_provider(tmp_path):
    create_dat_file(tmp_path / "a")
    create_dat_file(tmp_path / "b")

    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "a")
    p2 = LocalFolderProvider(tmp_path / "b")

    manager.add_provider(p1)
    manager.add_provider(p2)

    record = manager.load_record("naca0012")

    assert record.name == "naca0012"


def test_load_record_case_insensitive(tmp_path):
    create_dat_file(
        tmp_path,
        "NACA0012.dat",
    )

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    record = manager.load_record("naca0012")

    assert record.name.lower() == "naca0012"


def test_load_record_multiple_calls(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert (
        manager.load_record("naca0012")
        ==
        manager.load_record("naca0012")
    )

# ==========================================================
# Sprint 9 - Get Path
# ==========================================================


def test_get_path_empty():
    manager = MultiProvider()

    assert manager.get_path("naca0012") is None


def test_get_path_missing(tmp_path):
    manager = MultiProvider()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert manager.get_path("missing") is None


def test_get_path_existing(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    path = manager.get_path("naca0012")

    assert path is not None


def test_get_path_type(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    path = manager.get_path("naca0012")

    assert isinstance(path, Path)


def test_get_path_filename(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    path = manager.get_path("naca0012")

    assert path.name == "naca0012.dat"


def test_get_path_repeatability(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert (
        manager.get_path("naca0012")
        ==
        manager.get_path("naca0012")
    )


def test_get_path_case_insensitive(tmp_path):
    create_dat_file(
        tmp_path,
        "NACA0012.dat",
    )

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    path = manager.get_path("naca0012")

    assert path.name.lower() == "naca0012.dat"


def test_get_path_first_provider(tmp_path):
    create_dat_file(tmp_path / "a")
    create_dat_file(tmp_path / "b")

    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "a")
    p2 = LocalFolderProvider(tmp_path / "b")

    manager.add_provider(p1)
    manager.add_provider(p2)

    path = manager.get_path("naca0012")

    assert path.parent == (tmp_path / "a")


def test_get_path_after_remove(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    manager.remove_provider(provider)

    assert manager.get_path("naca0012") is None


def test_get_path_multiple_calls(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    a = manager.get_path("naca0012")

    b = manager.get_path("naca0012")

    assert a == b

# ==========================================================
# Sprint 10 - Integration
# ==========================================================


def test_integration_lookup_then_load(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()
    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.lookup_provider("naca0012") is provider
    assert manager.load_record("naca0012") is not None


def test_integration_lookup_then_get_path(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()
    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.lookup_provider("naca0012") is provider
    assert manager.get_path("naca0012") is not None


def test_integration_load_matches_path(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()
    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    record = manager.load_record("naca0012")
    path = manager.get_path("naca0012")

    assert record.filename == path


def test_integration_primary_is_lookup_provider(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()
    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.primary_provider() is manager.lookup_provider("naca0012")


def test_integration_remove_breaks_lookup(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()
    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)
    manager.remove_provider(provider)

    assert manager.lookup_provider("naca0012") is None


def test_integration_remove_breaks_load(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()
    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)
    manager.remove_provider(provider)

    assert manager.load_record("naca0012") is None


def test_integration_remove_breaks_get_path(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()
    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)
    manager.remove_provider(provider)

    assert manager.get_path("naca0012") is None


def test_integration_two_providers_first_wins(tmp_path):
    create_dat_file(tmp_path / "a")
    create_dat_file(tmp_path / "b")

    manager = MultiProvider()

    p1 = LocalFolderProvider(tmp_path / "a")
    p2 = LocalFolderProvider(tmp_path / "b")

    manager.add_provider(p1)
    manager.add_provider(p2)

    assert manager.lookup_provider("naca0012") is p1


def test_integration_provider_count(tmp_path):
    manager = MultiProvider()

    manager.add_provider(LocalFolderProvider(tmp_path / "1"))
    manager.add_provider(LocalFolderProvider(tmp_path / "2"))

    assert len(manager.list_providers()) == 2


def test_integration_complete_workflow(tmp_path):
    create_dat_file(tmp_path)

    manager = MultiProvider()

    provider = LocalFolderProvider(tmp_path)

    manager.add_provider(provider)

    assert manager.primary_provider() is provider
    assert manager.lookup_provider("naca0012") is provider
    assert manager.load_record("naca0012") is not None
    assert manager.get_path("naca0012") is not None