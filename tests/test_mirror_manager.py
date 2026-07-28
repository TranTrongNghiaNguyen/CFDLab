from cfdlab.airfoil.mirror import MirrorManager
from cfdlab.airfoil.multiprovider import MultiProvider
from cfdlab.airfoil.providers.local import LocalFolderProvider
from cfdlab.airfoil.metadata import (
    AirfoilRecord,
)


# ==========================================================
# Sprint 1 - MirrorManager
# ==========================================================


def test_creation():
    manager = MirrorManager()

    assert manager is not None


def test_provider_type():
    manager = MirrorManager()

    assert isinstance(
        manager.providers,
        MultiProvider,
    )


def test_provider_empty():
    manager = MirrorManager()

    assert (
        len(
            manager.list_providers()
        )
        == 0
    )


def test_add_provider():
    manager = MirrorManager()

    provider = LocalFolderProvider(".")

    manager.add_provider(provider)

    assert (
        len(
            manager.list_providers()
        )
        == 1
    )


def test_remove_provider():
    manager = MirrorManager()

    provider = LocalFolderProvider(".")

    manager.add_provider(provider)

    manager.remove_provider(provider)

    assert (
        len(
            manager.list_providers()
        )
        == 0
    )


def test_list_returns_tuple():
    manager = MirrorManager()

    assert isinstance(
        manager.list_providers(),
        tuple,
    )


def test_repeatability():
    a = MirrorManager()
    b = MirrorManager()

    assert (
        type(a.providers)
        is
        type(b.providers)
    )


def test_identity():
    manager = MirrorManager()

    assert (
        manager.providers
        is
        manager.providers
    )


def test_multiple_instances():
    a = MirrorManager()
    b = MirrorManager()

    a.add_provider(
        LocalFolderProvider(".")
    )

    assert (
        len(
            b.list_providers()
        )
        == 0
    )


def test_returns_none():
    manager = MirrorManager()

    provider = LocalFolderProvider(".")

    assert (
        manager.add_provider(
            provider,
        )
        is None
    )

# ==========================================================
# Sprint 2 - First Available Strategy
# ==========================================================


def create_dat_file(
    tmp_path,
    name="naca2412.dat",
):
    """
    Create a DAT file.
    """
    filename = tmp_path / name

    filename.write_text(
        "0.0 0.0\n1.0 0.0\n",
    )

    return filename


def test_exists_empty():
    manager = MirrorManager()

    assert manager.exists(
        "naca2412",
    ) is False


def test_exists_found(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert manager.exists(
        "naca2412",
    )


def test_exists_missing(tmp_path):
    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert (
        manager.exists(
            "missing",
        )
        is False
    )


def test_load_record_empty():
    manager = MirrorManager()

    assert (
        manager.load_record(
            "naca2412",
        )
        is None
    )


def test_load_record_found(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    record = manager.load_record(
        "naca2412",
    )

    assert record is not None


def test_load_record_type(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    record = manager.load_record(
        "naca2412",
    )

    assert isinstance(
        record,
        AirfoilRecord,
    )


def test_load_record_name(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    record = manager.load_record(
        "naca2412",
    )

    assert (
        record.name
        ==
        "naca2412"
    )


def test_load_record_missing(tmp_path):
    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert (
        manager.load_record(
            "missing",
        )
        is None
    )


def test_exists_repeatability(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert (
        manager.exists(
            "naca2412",
        )
        ==
        manager.exists(
            "naca2412",
        )
    )


def test_load_record_repeatability(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path)
    )

    assert (
        manager.load_record(
            "naca2412",
        ).name
        ==
        manager.load_record(
            "naca2412",
        ).name
    )

# ==========================================================
# Sprint 3 - Strategy Validation
# ==========================================================


class DummyProvider:
    def __init__(
        self,
        name,
        exists=False,
    ):
        self.name = name
        self._exists = exists

    def exists(
        self,
        airfoil,
    ):
        return self._exists

    def load_record(
        self,
        airfoil,
    ):
        if self._exists:
            return self.name

        return None


def test_priority_default():
    manager = MirrorManager()

    provider = DummyProvider("local")

    manager.add_provider(provider)

    providers = manager.list_providers()

    assert providers[0] is provider


def test_priority_first_available():
    manager = MirrorManager()

    manager.add_provider(
        DummyProvider(
            "first",
            exists=False,
        )
    )

    manager.add_provider(
        DummyProvider(
            "second",
            exists=True,
        )
    )

    assert (
        manager.load_record("naca2412")
        ==
        "second"
    )


def test_priority_repeatability():
    manager = MirrorManager()

    manager.add_provider(
        DummyProvider(
            "provider",
            exists=True,
        )
    )

    assert (
        manager.load_record("x")
        ==
        manager.load_record("x")
    )


def test_priority_missing():
    manager = MirrorManager()

    manager.add_provider(
        DummyProvider(
            "provider",
            exists=False,
        )
    )

    assert (
        manager.load_record("x")
        is None
    )


def test_priority_exists():
    manager = MirrorManager()

    manager.add_provider(
        DummyProvider(
            "provider",
            exists=True,
        )
    )

    assert manager.exists("x")

# ==========================================================
# Sprint 4 - Priority Strategy
# ==========================================================


def test_priority_default_zero():
    manager = MirrorManager()

    provider = DummyProvider("local")

    manager.add_provider(provider)

    assert (
        manager.list_providers()[0]
        is provider
    )


def test_priority_high_first():
    manager = MirrorManager()

    low = DummyProvider(
        "low",
        exists=True,
    )

    high = DummyProvider(
        "high",
        exists=True,
    )

    manager.add_provider(
        low,
        priority=10,
    )

    manager.add_provider(
        high,
        priority=100,
    )

    assert (
        manager.load_record("x")
        ==
        "high"
    )


def test_priority_sorting():
    manager = MirrorManager()

    p1 = DummyProvider("p1")
    p2 = DummyProvider("p2")
    p3 = DummyProvider("p3")

    manager.add_provider(
        p1,
        priority=10,
    )

    manager.add_provider(
        p2,
        priority=50,
    )

    manager.add_provider(
        p3,
        priority=100,
    )

    providers = manager.list_providers()

    assert providers == (
        p3,
        p2,
        p1,
    )


def test_priority_same_priority():
    manager = MirrorManager()

    p1 = DummyProvider("a")
    p2 = DummyProvider("b")

    manager.add_provider(
        p1,
        priority=10,
    )

    manager.add_provider(
        p2,
        priority=10,
    )

    providers = manager.list_providers()

    assert providers == (
        p1,
        p2,
    )


def test_priority_exists_uses_order():
    manager = MirrorManager()

    low = DummyProvider(
        "low",
        exists=False,
    )

    high = DummyProvider(
        "high",
        exists=True,
    )

    manager.add_provider(
        low,
        priority=10,
    )

    manager.add_provider(
        high,
        priority=100,
    )

    assert manager.exists("x")

# ==========================================================
# Sprint A - Dependency Injection
# ==========================================================

from cfdlab.airfoil.cache import CacheManager
from cfdlab.airfoil.download import DownloadManager


def test_downloader_exists():
    manager = MirrorManager()

    assert (
        manager.downloader
        is not None
    )


def test_cache_exists():
    manager = MirrorManager()

    assert (
        manager.cache
        is not None
    )


def test_downloader_type():
    manager = MirrorManager()

    assert isinstance(
        manager.downloader,
        DownloadManager,
    )


def test_cache_type():
    manager = MirrorManager()

    assert isinstance(
        manager.cache,
        CacheManager,
    )


def test_custom_downloader():
    downloader = DownloadManager()

    manager = MirrorManager(
        downloader=downloader,
    )

    assert (
        manager.downloader
        is downloader
    )


def test_custom_cache():
    cache = CacheManager()

    manager = MirrorManager(
        cache=cache,
    )

    assert (
        manager.cache
        is cache
    )


def test_custom_both():
    downloader = DownloadManager()

    cache = CacheManager()

    manager = MirrorManager(
        downloader=downloader,
        cache=cache,
    )

    assert (
        manager.downloader
        is downloader
    )

    assert (
        manager.cache
        is cache
    )


def test_dependency_multiple_instances():
    a = MirrorManager()
    b = MirrorManager()

    assert a.downloader is not b.downloader
    assert a.cache is not b.cache

# ==========================================================
# Sprint B - Resolve API
# ==========================================================


def test_resolve_missing():
    manager = MirrorManager()

    assert (
        manager.resolve(
            "missing",
        )
        is None
    )


def test_resolve_existing(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path),
    )

    record = manager.resolve(
        "naca2412",
    )

    assert record is not None


def test_resolve_returns_record(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path),
    )

    record = manager.resolve(
        "naca2412",
    )

    assert isinstance(
        record,
        AirfoilRecord,
    )


def test_resolve_repeatability(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path),
    )

    assert (
        manager.resolve(
            "naca2412",
        ).name
        ==
        manager.resolve(
            "naca2412",
        ).name
    )


def test_resolve_uses_priority():
    manager = MirrorManager()

    low = DummyProvider(
        "low",
        exists=True,
    )

    high = DummyProvider(
        "high",
        exists=True,
    )

    manager.add_provider(
        low,
        priority=10,
    )

    manager.add_provider(
        high,
        priority=100,
    )

    assert (
        manager.resolve("x")
        ==
        "high"
    )

# ==========================================================
# Sprint C - Resolve Workflow
# ==========================================================

def test_resolve_local_first(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path),
    )

    record = manager.resolve("naca2412")

    assert record.name == "naca2412"


def test_resolve_missing_returns_none():
    manager = MirrorManager()

    assert manager.resolve("unknown") is None


def test_resolve_repeatability_workflow(tmp_path):
    create_dat_file(tmp_path)

    manager = MirrorManager()

    manager.add_provider(
        LocalFolderProvider(tmp_path),
    )

    a = manager.resolve("naca2412")
    b = manager.resolve("naca2412")

    assert a.name == b.name


def test_resolve_priority_workflow():
    manager = MirrorManager()

    low = DummyProvider(
        "low",
        exists=False,
    )

    high = DummyProvider(
        "high",
        exists=True,
    )

    manager.add_provider(
        low,
        priority=10,
    )

    manager.add_provider(
        high,
        priority=100,
    )

    assert manager.resolve("x") == "high"

# ==========================================================
# Sprint D - Remote Resolution
# ==========================================================


class DummyDownloadManager:

    def __init__(self):
        self.called = False

    def resolve(
        self,
        name,
    ):
        self.called = True

        return None


def test_remote_called_when_local_missing():
    downloader = DummyDownloadManager()

    manager = MirrorManager(
        downloader=downloader,
    )

    manager.resolve(
        "missing",
    )

    assert downloader.called


def test_remote_not_called_when_local_found(tmp_path):
    create_dat_file(tmp_path)

    downloader = DummyDownloadManager()

    manager = MirrorManager(
        downloader=downloader,
    )

    manager.add_provider(
        LocalFolderProvider(tmp_path),
    )

    manager.resolve(
        "naca2412",
    )

    assert (
        downloader.called
        is False
    )


def test_remote_returns_none():
    downloader = DummyDownloadManager()

    manager = MirrorManager(
        downloader=downloader,
    )

    assert (
        manager.resolve(
            "missing",
        )
        is None
    )


def test_remote_repeatability():
    downloader = DummyDownloadManager()

    manager = MirrorManager(
        downloader=downloader,
    )

    manager.resolve(
        "missing",
    )

    manager.resolve(
        "missing",
    )

    assert downloader.called

# ==========================================================
# Sprint E2 - Automatic Cache Registration
# ==========================================================

class DummyCacheManager:

    def __init__(self):
        self.called = False
        self.path = None

    def register_file(
        self,
        path,
    ):
        self.called = True
        self.path = path

        return path
    
    def load_record(
        self,
        path,
    ):
        return path


class DummyResolveDownloadManager:

    def __init__(
        self,
        filename=None,
    ):
        self.filename = filename

    def resolve(
        self,
        name,
    ):
        return self.filename


def test_cache_called_after_download(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text(
        "0.0 0.0\n1.0 0.0\n",
    )

    downloader = DummyResolveDownloadManager(
        filename,
    )

    cache = DummyCacheManager()

    manager = MirrorManager(
        downloader=downloader,
        cache=cache,
    )

    manager.resolve(
        "naca2412",
    )

    assert cache.called


def test_cache_receives_path(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text(
        "0.0 0.0\n1.0 0.0\n",
    )

    downloader = DummyResolveDownloadManager(
        filename,
    )

    cache = DummyCacheManager()

    manager = MirrorManager(
        downloader=downloader,
        cache=cache,
    )

    manager.resolve(
        "naca2412",
    )

    assert (
        cache.path
        ==
        filename
    )


def test_cache_not_called_when_download_fails():
    downloader = DummyResolveDownloadManager(
        None,
    )

    cache = DummyCacheManager()

    manager = MirrorManager(
        downloader=downloader,
        cache=cache,
    )

    manager.resolve(
        "missing",
    )

    assert (
        cache.called
        is False
    )


def test_cache_repeatability(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text(
        "0.0 0.0\n1.0 0.0\n",
    )

    downloader = DummyResolveDownloadManager(
        filename,
    )

    cache = DummyCacheManager()

    manager = MirrorManager(
        downloader=downloader,
        cache=cache,
    )

    manager.resolve(
        "naca2412",
    )

    manager.resolve(
        "naca2412",
    )

    assert (
        cache.path
        ==
        filename
    )

# ==========================================================
# Sprint E3 - Reload From Cache
# ==========================================================


class DummyCacheReloadManager:

    def __init__(self):
        self.called = False

    def register_file(
        self,
        path,
    ):
        return path

    def load_record(
        self,
        path,
    ):
        self.called = True
        return "record"


def test_reload_after_cache(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text("")

    downloader = DummyResolveDownloadManager(
        filename,
    )

    cache = DummyCacheReloadManager()

    manager = MirrorManager(
        downloader=downloader,
        cache=cache,
    )

    assert (
        manager.resolve(
            "naca2412",
        )
        ==
        "record"
    )


def test_reload_called(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text("")

    downloader = DummyResolveDownloadManager(
        filename,
    )

    cache = DummyCacheReloadManager()

    manager = MirrorManager(
        downloader=downloader,
        cache=cache,
    )

    manager.resolve(
        "naca2412",
    )

    assert cache.called


def test_reload_repeatability(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text("")

    downloader = DummyResolveDownloadManager(
        filename,
    )

    cache = DummyCacheReloadManager()

    manager = MirrorManager(
        downloader=downloader,
        cache=cache,
    )

    assert (
        manager.resolve(
            "naca2412",
        )
        ==
        manager.resolve(
            "naca2412",
        )
    )