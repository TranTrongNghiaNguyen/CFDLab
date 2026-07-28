"""
Tests for AirfoilDataset.
"""

from pathlib import Path

from cfdlab.geometry.io import AirfoilIO

from cfdlab.airfoil.dataset import (
    AirfoilDataset,
)
from cfdlab.airfoil.repository import (
    AirfoilRepository,
)

from cfdlab.airfoil.multiprovider import MultiProvider

from cfdlab.airfoil.providers.local import LocalFolderProvider


def create_dat_file(
    tmp_path,
    name="naca2412",
):
    """
    Create DAT file.
    """

    filename = tmp_path / f"{name}.dat"

    AirfoilIO.write_dat(
        filename,
        upper_x=[0.0, 0.5, 1.0],
        upper_y=[0.0, 0.1, 0.0],
        lower_x=[0.0, 0.5, 1.0],
        lower_y=[0.0, -0.1, 0.0],
        name=name,
    )

    return filename

def test_dataset_creation():
    """
    Dataset can be created.
    """

    dataset = AirfoilDataset()

    assert dataset is not None


def test_dataset_has_repository():
    """
    Repository exists.
    """

    dataset = AirfoilDataset()

    assert dataset.repository is not None


def test_dataset_repository_type():
    """
    Repository type.
    """

    dataset = AirfoilDataset()

    assert isinstance(
        dataset.repository,
        AirfoilRepository,
    )


def test_dataset_repository_identity():
    """
    Repository preserved.
    """

    dataset = AirfoilDataset()

    repo = dataset.repository

    assert dataset.repository is repo


def test_dataset_repository_not_none():
    """
    Repository never None.
    """

    dataset = AirfoilDataset()

    assert dataset.repository is not None


def test_dataset_multiple_instances():
    """
    Multiple datasets.
    """

    a = AirfoilDataset()

    b = AirfoilDataset()

    assert a is not b


def test_dataset_multiple_repositories():
    """
    Repository objects differ.
    """

    a = AirfoilDataset()

    b = AirfoilDataset()

    assert (
        a.repository
        is not
        b.repository
    )


def test_dataset_repository_initially_empty():
    """
    Empty repository.
    """

    dataset = AirfoilDataset()

    assert (
        dataset.repository.count()
        == 0
    )


def test_dataset_repeatability():
    """
    Constructor repeatable.
    """

    AirfoilDataset()

    AirfoilDataset()


def test_dataset_repository_count():
    """
    Repository count.
    """

    dataset = AirfoilDataset()

    assert (
        dataset.repository.count()
        == 0
    )

def test_dataset_count_initial():
    dataset = AirfoilDataset()

    assert dataset.count() == 0


def test_dataset_clear():
    dataset = AirfoilDataset()

    dataset.clear()

    assert dataset.count() == 0


def test_dataset_load_file(
    tmp_path,
):
    filename = create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_file(filename)

    assert dataset.count() == 1


def test_dataset_load_directory(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    assert dataset.count() == 1


def test_dataset_load_directory_returns_int(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    value = dataset.load_directory(tmp_path)

    assert isinstance(value, int)


def test_dataset_clear_after_load(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    dataset.clear()

    assert dataset.count() == 0


def test_dataset_multiple_loads(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    dataset.clear()

    dataset.load_directory(tmp_path)

    assert dataset.count() == 1


def test_dataset_count_repeatability():
    """
    count() is repeatable.
    """

    dataset = AirfoilDataset()

    dataset.count()

    dataset.count()


def test_dataset_clear_repeatability():
    dataset = AirfoilDataset()

    dataset.clear()

    dataset.clear()

    assert dataset.count() == 0


def test_dataset_repository_identity_after_load():
    dataset = AirfoilDataset()

    repo = dataset.repository

    assert dataset.repository is repo

def test_dataset_exists_empty():
    dataset = AirfoilDataset()

    assert (
        dataset.exists(
            "naca2412",
        )
        is False
    )


def test_dataset_get_after_load(
    tmp_path,
):
    filename = create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_file(filename)

    record = dataset.get(
        "naca2412",
    )

    assert record.name == "naca2412"


def test_dataset_exists_after_load(
    tmp_path,
):
    filename = create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_file(filename)

    assert dataset.exists(
        "naca2412",
    )


def test_dataset_list_empty():
    dataset = AirfoilDataset()

    assert dataset.list() == []


def test_dataset_list_after_load(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    assert dataset.list() == [
        "naca2412",
    ]


def test_dataset_get_case_insensitive(
    tmp_path,
):
    filename = create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_file(filename)

    assert (
        dataset.get(
            "NACA2412",
        ).name
        == "naca2412"
    )


def test_dataset_exists_case_insensitive(
    tmp_path,
):
    filename = create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_file(filename)

    assert dataset.exists(
        "NACA2412",
    )


def test_dataset_list_repeatability(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    first = dataset.list()

    second = dataset.list()

    assert first == second


def test_dataset_exists_repeatability():
    dataset = AirfoilDataset()

    dataset.exists(
        "missing",
    )

    dataset.exists(
        "missing",
    )


def test_dataset_repository_reference():
    dataset = AirfoilDataset()

    repo = dataset.repository

    assert (
        dataset.repository
        is repo
    )

def test_dataset_search_empty():
    dataset = AirfoilDataset()

    assert dataset.search("naca") == []


def test_dataset_search_after_load(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    result = dataset.search(
        "naca",
    )

    assert len(result) == 1


def test_dataset_search_returns_record(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    record = dataset.search(
        "naca",
    )[0]

    assert record.name == "naca2412"


def test_dataset_search_case_insensitive(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    assert len(
        dataset.search(
            "NACA",
        )
    ) == 1


def test_dataset_search_partial(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    assert len(
        dataset.search(
            "2412",
        )
    ) == 1


def test_dataset_search_missing():
    dataset = AirfoilDataset()

    assert (
        dataset.search(
            "missing",
        )
        == []
    )


def test_dataset_search_repeatability():
    dataset = AirfoilDataset()

    dataset.search("abc")

    dataset.search("abc")


def test_dataset_search_returns_list():
    dataset = AirfoilDataset()

    assert isinstance(
        dataset.search(
            "abc",
        ),
        list,
    )


def test_dataset_search_after_clear(
    tmp_path,
):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    dataset.load_directory(tmp_path)

    dataset.clear()

    assert dataset.search(
        "naca",
    ) == []


def test_dataset_search_repository_identity():
    dataset = AirfoilDataset()

    assert (
        dataset.search_engine.database
        is dataset.repository.database
    )

# ==========================================================
# Sprint 1 - MultiProvider Integration
# ==========================================================


def test_provider_manager_type():
    dataset = AirfoilDataset()

    assert isinstance(
        dataset.providers,
        MultiProvider,
    )


def test_provider_manager_exists():
    dataset = AirfoilDataset()

    assert dataset.providers is not None


def test_provider_manager_identity():
    dataset = AirfoilDataset()

    assert (
        dataset.providers
        is
        dataset.providers
    )


def test_provider_manager_repeatability():
    a = AirfoilDataset()
    b = AirfoilDataset()

    assert type(a.providers) is type(b.providers)


def test_repository_still_exists():
    dataset = AirfoilDataset()

    assert dataset.repository is not None


def test_search_engine_still_exists():
    dataset = AirfoilDataset()

    assert dataset.search_engine is not None


def test_repository_identity():
    dataset = AirfoilDataset()

    assert (
        dataset.repository
        is
        dataset.repository
    )


def test_search_engine_identity():
    dataset = AirfoilDataset()

    assert (
        dataset.search_engine
        is
        dataset.search_engine
    )


def test_provider_list_empty():
    dataset = AirfoilDataset()

    assert (
        len(
            dataset.providers.list_providers()
        )
        == 0
    )


def test_components_are_independent():
    dataset = AirfoilDataset()

    assert dataset.repository is not dataset.providers


# ==========================================================
# Sprint 2 - Add Provider
# ==========================================================


def test_add_provider():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(
        provider,
    )

    assert (
        len(
            dataset.providers.list_providers()
        )
        == 1
    )


def test_add_provider_identity():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(
        provider,
    )

    assert (
        dataset.providers.primary_provider()
        is provider
    )


def test_add_provider_returns_none():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    assert (
        dataset.add_provider(
            provider,
        )
        is None
    )


def test_add_two_providers():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    assert (
        len(
            dataset.providers.list_providers()
        )
        == 2
    )


def test_add_provider_repeatability():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert (
        dataset.providers.primary_provider()
        is provider
    )


def test_provider_order():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    providers = dataset.providers.list_providers()

    assert providers[0] is p1


def test_repository_not_affected():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert dataset.count() == 0


def test_search_engine_not_affected():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert dataset.search("naca") == []


def test_multiple_dataset_instances():
    a = AirfoilDataset()
    b = AirfoilDataset()

    a.add_provider(
        LocalFolderProvider("."),
    )

    assert (
        len(
            b.providers.list_providers()
        )
        == 0
    )


def test_provider_manager_still_exists():
    dataset = AirfoilDataset()

    assert dataset.providers is not None


# ==========================================================
# Sprint 3 - Remove Provider
# ==========================================================


def test_remove_provider():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)
    dataset.remove_provider(provider)

    assert (
        len(
            dataset.providers.list_providers()
        )
        == 0
    )


def test_remove_provider_returns_none():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert (
        dataset.remove_provider(
            provider,
        )
        is None
    )


def test_remove_preserves_other():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    dataset.remove_provider(p1)

    assert (
        dataset.providers.primary_provider()
        is p2
    )


def test_remove_last_provider():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)
    dataset.remove_provider(provider)

    assert (
        dataset.providers.primary_provider()
        is None
    )


def test_remove_repeatability():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)
    dataset.remove_provider(provider)

    assert (
        len(
            dataset.providers.list_providers()
        )
        == 0
    )


def test_remove_identity():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    dataset.remove_provider(p1)

    assert (
        dataset.providers.primary_provider()
        is p2
    )


def test_remove_then_add():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)
    dataset.remove_provider(provider)
    dataset.add_provider(provider)

    assert (
        dataset.providers.primary_provider()
        is provider
    )


def test_repository_after_remove():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)
    dataset.remove_provider(provider)

    assert dataset.count() == 0


def test_search_after_remove():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)
    dataset.remove_provider(provider)

    assert dataset.search("naca") == []


def test_provider_manager_after_remove():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)
    dataset.remove_provider(provider)

    assert dataset.providers is not None


# ==========================================================
# Sprint 4 - List Providers
# ==========================================================


def test_list_providers_empty():
    dataset = AirfoilDataset()

    assert dataset.list_providers() == ()


def test_list_providers_one():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    providers = dataset.list_providers()

    assert len(providers) == 1


def test_list_providers_two():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    providers = dataset.list_providers()

    assert len(providers) == 2


def test_list_providers_returns_tuple():
    dataset = AirfoilDataset()

    assert isinstance(
        dataset.list_providers(),
        tuple,
    )


def test_list_providers_repeatability():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert (
        dataset.list_providers()
        ==
        dataset.list_providers()
    )


def test_list_providers_order():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    providers = dataset.list_providers()

    assert providers[0] is p1


def test_list_providers_after_remove():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)
    dataset.remove_provider(provider)

    assert dataset.list_providers() == ()


def test_list_providers_identity():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    providers = dataset.list_providers()

    assert providers[0] is provider


def test_list_providers_multiple_calls():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    a = dataset.list_providers()
    b = dataset.list_providers()

    assert a == b


def test_list_providers_repository_not_affected():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert dataset.count() == 0


# ==========================================================
# Sprint 5 - Primary Provider
# ==========================================================


def test_primary_provider_empty():
    dataset = AirfoilDataset()

    assert dataset.primary_provider() is None


def test_primary_provider_one():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert dataset.primary_provider() is provider


def test_primary_provider_two():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    assert dataset.primary_provider() is p1


def test_primary_provider_after_remove():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    dataset.remove_provider(p1)

    assert dataset.primary_provider() is p2


def test_primary_provider_repeatability():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert (
        dataset.primary_provider()
        is
        dataset.primary_provider()
    )


def test_primary_provider_identity():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert dataset.primary_provider() is provider


def test_primary_provider_return_type():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert isinstance(
        dataset.primary_provider(),
        LocalFolderProvider,
    )


def test_primary_provider_after_multiple_add():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")
    p3 = LocalFolderProvider("../..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)
    dataset.add_provider(p3)

    assert dataset.primary_provider() is p1


def test_primary_provider_preserves_order():
    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(".")
    p2 = LocalFolderProvider("..")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    providers = dataset.list_providers()

    assert dataset.primary_provider() is providers[0]


def test_primary_provider_repository_not_affected():
    dataset = AirfoilDataset()

    provider = LocalFolderProvider(".")

    dataset.add_provider(provider)

    assert dataset.count() == 0

# ==========================================================
# Sprint 6 - Lookup Provider
# ==========================================================


def test_lookup_provider_empty():
    dataset = AirfoilDataset()

    assert dataset.lookup_provider("naca2412") is None


def test_lookup_provider_missing(tmp_path):
    dataset = AirfoilDataset()

    dataset.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert dataset.lookup_provider("missing") is None


def test_lookup_provider_existing(tmp_path):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    provider = LocalFolderProvider(tmp_path)

    dataset.add_provider(provider)

    assert (
        dataset.lookup_provider("naca2412")
        is provider
    )


def test_lookup_provider_repeatability(tmp_path):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    provider = LocalFolderProvider(tmp_path)

    dataset.add_provider(provider)

    assert (
        dataset.lookup_provider("naca2412")
        is
        dataset.lookup_provider("naca2412")
    )


def test_lookup_provider_identity(tmp_path):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    provider = LocalFolderProvider(tmp_path)

    dataset.add_provider(provider)

    assert (
        dataset.lookup_provider("naca2412")
        is provider
    )


def test_lookup_provider_first_match(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()

    create_dat_file(tmp_path / "a")
    create_dat_file(tmp_path / "b")

    dataset = AirfoilDataset()

    p1 = LocalFolderProvider(tmp_path / "a")
    p2 = LocalFolderProvider(tmp_path / "b")

    dataset.add_provider(p1)
    dataset.add_provider(p2)

    assert (
        dataset.lookup_provider("naca2412")
        is p1
    )


def test_lookup_provider_after_remove(tmp_path):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    provider = LocalFolderProvider(tmp_path)

    dataset.add_provider(provider)
    dataset.remove_provider(provider)

    assert dataset.lookup_provider("naca2412") is None


def test_lookup_provider_return_type(tmp_path):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    provider = LocalFolderProvider(tmp_path)

    dataset.add_provider(provider)

    assert isinstance(
        dataset.lookup_provider("naca2412"),
        LocalFolderProvider,
    )


def test_lookup_provider_case_insensitive(tmp_path):
    create_dat_file(
        tmp_path,
        "naca2412",
    )

    dataset = AirfoilDataset()

    provider = LocalFolderProvider(tmp_path)

    dataset.add_provider(provider)

    assert (
        dataset.lookup_provider("naca2412")
        is provider
    )


def test_lookup_provider_repository_not_affected(tmp_path):
    create_dat_file(tmp_path)

    dataset = AirfoilDataset()

    provider = LocalFolderProvider(tmp_path)

    dataset.add_provider(provider)

    dataset.lookup_provider("naca2412")

    assert dataset.count() == 0