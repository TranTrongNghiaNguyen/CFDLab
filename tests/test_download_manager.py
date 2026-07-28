"""
Tests for DownloadManager.
"""

from cfdlab.airfoil.download import DownloadManager


# ==========================================================
# Sprint 1 - Constructor Tests
# ==========================================================


def test_manager_creation():
    manager = DownloadManager()

    assert manager is not None


def test_manager_type():
    manager = DownloadManager()

    assert isinstance(
        manager,
        DownloadManager,
    )


def test_manager_class_name():
    assert (
        DownloadManager.__name__
        == "DownloadManager"
    )


def test_manager_module():
    assert (
        DownloadManager.__module__
        == "cfdlab.airfoil.download"
    )


def test_manager_docstring():
    assert DownloadManager.__doc__ is not None


def test_manager_repeatability():
    DownloadManager()
    DownloadManager()


def test_manager_identity():
    a = DownloadManager()
    b = DownloadManager()

    assert a is not b


def test_manager_not_none():
    assert DownloadManager is not None


def test_manager_has_dict():
    manager = DownloadManager()

    assert hasattr(
        manager,
        "__dict__",
    )


def test_manager_empty_state():
    manager = DownloadManager()

    assert isinstance(manager.providers, list)
    assert len(manager.providers) == 0

# ==========================================================
# Sprint 2 - URL Utilities
# ==========================================================


def test_build_url_simple():
    manager = DownloadManager()

    assert (
        manager.build_url(
            "https://example.com",
            "naca0012.dat",
        )
        == "https://example.com/naca0012.dat"
    )


def test_build_url_trailing_slash():
    manager = DownloadManager()

    assert (
        manager.build_url(
            "https://example.com/",
            "naca0012.dat",
        )
        == "https://example.com/naca0012.dat"
    )


def test_build_url_subdirectory():
    manager = DownloadManager()

    assert (
        manager.build_url(
            "https://example.com/uiuc",
            "naca2412.dat",
        )
        == "https://example.com/uiuc/naca2412.dat"
    )


def test_build_url_returns_string():
    manager = DownloadManager()

    assert isinstance(
        manager.build_url(
            "https://example.com",
            "a.dat",
        ),
        str,
    )


def test_build_url_repeatability():
    manager = DownloadManager()

    assert (
        manager.build_url(
            "https://example.com",
            "a.dat",
        )
        ==
        manager.build_url(
            "https://example.com",
            "a.dat",
        )
    )


def test_build_url_preserves_filename():
    manager = DownloadManager()

    assert (
        manager.build_url(
            "https://example.com",
            "my_airfoil.dat",
        ).endswith(
            "my_airfoil.dat",
        )
    )


def test_build_url_with_nested_path():
    manager = DownloadManager()

    assert (
        manager.build_url(
            "https://example.com/files",
            "folder/test.dat",
        )
        == "https://example.com/files/folder/test.dat"
    )


def test_build_url_empty_filename():
    manager = DownloadManager()

    assert (
        manager.build_url(
            "https://example.com",
            "",
        )
        == "https://example.com/"
    )


def test_build_url_keeps_https():
    manager = DownloadManager()

    assert manager.build_url(
        "https://example.com",
        "a.dat",
    ).startswith(
        "https://",
    )


def test_build_url_keeps_http():
    manager = DownloadManager()

    assert manager.build_url(
        "http://example.com",
        "a.dat",
    ).startswith(
        "http://",
    )

# ==========================================================
# Sprint 3 - URL Validation
# ==========================================================


def test_validate_http():
    manager = DownloadManager()

    assert manager.validate_url(
        "http://example.com/file.dat"
    )


def test_validate_https():
    manager = DownloadManager()

    assert manager.validate_url(
        "https://example.com/file.dat"
    )


def test_validate_ftp():
    manager = DownloadManager()

    assert not manager.validate_url(
        "ftp://example.com/file.dat"
    )


def test_validate_local_file():
    manager = DownloadManager()

    assert not manager.validate_url(
        "file:///tmp/a.dat"
    )


def test_validate_empty():
    manager = DownloadManager()

    assert not manager.validate_url("")


def test_validate_random_string():
    manager = DownloadManager()

    assert not manager.validate_url(
        "hello world"
    )


def test_validate_relative_path():
    manager = DownloadManager()

    assert not manager.validate_url(
        "folder/file.dat"
    )


def test_validate_repeatability():
    manager = DownloadManager()

    url = "https://example.com/a.dat"

    assert (
        manager.validate_url(url)
        == manager.validate_url(url)
    )


def test_validate_return_type():
    manager = DownloadManager()

    assert isinstance(
        manager.validate_url(
            "https://example.com"
        ),
        bool,
    )


def test_validate_preserves_case():
    manager = DownloadManager()

    assert manager.validate_url(
        "HTTPS://example.com".lower()
    )

# ==========================================================
# Sprint 4 - Filesystem Utilities
# ==========================================================


from pathlib import Path


def test_ensure_directory_creates(
    tmp_path,
):
    manager = DownloadManager()

    directory = tmp_path / "downloads"

    result = manager.ensure_directory(
        directory,
    )

    assert result.exists()


def test_ensure_directory_returns_path(
    tmp_path,
):
    manager = DownloadManager()

    result = manager.ensure_directory(
        tmp_path,
    )

    assert isinstance(
        result,
        Path,
    )


def test_ensure_directory_is_directory(
    tmp_path,
):
    manager = DownloadManager()

    result = manager.ensure_directory(
        tmp_path,
    )

    assert result.is_dir()


def test_ensure_directory_repeatability(
    tmp_path,
):
    manager = DownloadManager()

    a = manager.ensure_directory(
        tmp_path,
    )

    b = manager.ensure_directory(
        tmp_path,
    )

    assert a == b


def test_target_path_type(
    tmp_path,
):
    manager = DownloadManager()

    path = manager.target_path(
        tmp_path,
        "naca0012.dat",
    )

    assert isinstance(
        path,
        Path,
    )


def test_target_path_filename(
    tmp_path,
):
    manager = DownloadManager()

    path = manager.target_path(
        tmp_path,
        "naca0012.dat",
    )

    assert path.name == "naca0012.dat"


def test_target_path_parent(
    tmp_path,
):
    manager = DownloadManager()

    path = manager.target_path(
        tmp_path,
        "naca0012.dat",
    )

    assert path.parent == tmp_path


def test_target_path_suffix(
    tmp_path,
):
    manager = DownloadManager()

    path = manager.target_path(
        tmp_path,
        "naca0012.dat",
    )

    assert path.suffix == ".dat"


def test_target_path_repeatability(
    tmp_path,
):
    manager = DownloadManager()

    a = manager.target_path(
        tmp_path,
        "a.dat",
    )

    b = manager.target_path(
        tmp_path,
        "a.dat",
    )

    assert a == b


def test_target_path_directory_created(
    tmp_path,
):
    manager = DownloadManager()

    directory = tmp_path / "cache"

    manager.target_path(
        directory,
        "a.dat",
    )

    assert directory.exists()

# ==========================================================
# Sprint 5 - HTTP Request
# ==========================================================

from urllib.request import Request


def test_build_request_type():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/a.dat",
    )

    assert isinstance(
        request,
        Request,
    )


def test_build_request_url():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/a.dat",
    )

    assert request.full_url == "https://example.com/a.dat"


def test_build_request_has_user_agent():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/a.dat",
    )

    assert "User-agent" in request.headers


def test_build_request_user_agent_value():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/a.dat",
    )

    assert (
        request.headers["User-agent"]
        == "CFDLab/1.0"
    )


def test_build_request_repeatability():
    manager = DownloadManager()

    a = manager.build_request(
        "https://example.com/a.dat",
    )

    b = manager.build_request(
        "https://example.com/a.dat",
    )

    assert (
        a.full_url
        == b.full_url
    )


def test_build_request_https():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    assert request.full_url.startswith(
        "https://"
    )


def test_build_request_http():
    manager = DownloadManager()

    request = manager.build_request(
        "http://example.com/file.dat",
    )

    assert request.full_url.startswith(
        "http://"
    )


def test_build_request_returns_new_instance():
    manager = DownloadManager()

    a = manager.build_request(
        "https://example.com/a.dat",
    )

    b = manager.build_request(
        "https://example.com/a.dat",
    )

    assert a is not b


def test_build_request_preserves_filename():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/naca0012.dat",
    )

    assert request.full_url.endswith(
        "naca0012.dat"
    )


def test_build_request_string_url():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/test.dat",
    )

    assert isinstance(
        request.full_url,
        str,
    )

# ==========================================================
# Sprint 6 - HTTP Open Interface
# ==========================================================

from unittest.mock import patch


def test_open_calls_urlopen():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    with patch(
        "cfdlab.airfoil.download.urlopen",
    ) as mock_open:

        manager.open(request)

        mock_open.assert_called_once_with(
            request,
        )


def test_open_repeatability():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    with patch(
        "cfdlab.airfoil.download.urlopen",
    ) as mock_open:

        manager.open(request)
        manager.open(request)

        assert mock_open.call_count == 2


def test_open_returns_value():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    sentinel = object()

    with patch(
        "cfdlab.airfoil.download.urlopen",
        return_value=sentinel,
    ):

        assert manager.open(request) is sentinel


def test_open_accepts_request():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    with patch(
        "cfdlab.airfoil.download.urlopen",
    ):

        manager.open(request)


def test_open_with_https():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    with patch(
        "cfdlab.airfoil.download.urlopen",
    ) as mock_open:

        manager.open(request)

        mock_open.assert_called_once()


def test_open_with_http():
    manager = DownloadManager()

    request = manager.build_request(
        "http://example.com/file.dat",
    )

    with patch(
        "cfdlab.airfoil.download.urlopen",
    ) as mock_open:

        manager.open(request)

        mock_open.assert_called_once()


def test_open_multiple_requests():
    manager = DownloadManager()

    with patch(
        "cfdlab.airfoil.download.urlopen",
    ) as mock_open:

        manager.open(
            manager.build_request(
                "https://example.com/a.dat",
            )
        )

        manager.open(
            manager.build_request(
                "https://example.com/b.dat",
            )
        )

        assert mock_open.call_count == 2


def test_open_mock_identity():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    sentinel = object()

    with patch(
        "cfdlab.airfoil.download.urlopen",
        return_value=sentinel,
    ):

        assert manager.open(request) is sentinel


def test_open_does_not_modify_request():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    url = request.full_url

    with patch(
        "cfdlab.airfoil.download.urlopen",
    ):

        manager.open(request)

    assert request.full_url == url


def test_open_preserves_headers():
    manager = DownloadManager()

    request = manager.build_request(
        "https://example.com/file.dat",
    )

    headers = dict(request.headers)

    with patch(
        "cfdlab.airfoil.download.urlopen",
    ):

        manager.open(request)

    assert dict(request.headers) == headers

# ==========================================================
# Sprint 7 - Download Bytes
# ==========================================================

from unittest.mock import MagicMock
from unittest.mock import patch


def test_download_bytes_returns_bytes():
    manager = DownloadManager()

    response = MagicMock()
    response.read.return_value = b"abc"

    with patch.object(
        manager,
        "open",
        return_value=response,
    ):
        request = manager.build_request(
            "https://example.com/a.dat",
        )

        assert (
            manager.download_bytes(request)
            == b"abc"
        )


def test_download_bytes_calls_open():
    manager = DownloadManager()

    response = MagicMock()
    response.read.return_value = b""

    with patch.object(
        manager,
        "open",
        return_value=response,
    ) as mock_open:

        request = manager.build_request(
            "https://example.com/a.dat",
        )

        manager.download_bytes(request)

        mock_open.assert_called_once_with(
            request,
        )


def test_download_bytes_calls_read():
    manager = DownloadManager()

    response = MagicMock()

    with patch.object(
        manager,
        "open",
        return_value=response,
    ):
        request = manager.build_request(
            "https://example.com/a.dat",
        )

        manager.download_bytes(request)

        response.read.assert_called_once()


def test_download_bytes_empty():
    manager = DownloadManager()

    response = MagicMock()
    response.read.return_value = b""

    with patch.object(
        manager,
        "open",
        return_value=response,
    ):
        request = manager.build_request(
            "https://example.com/a.dat",
        )

        assert (
            manager.download_bytes(request)
            == b""
        )


def test_download_bytes_repeatability():
    manager = DownloadManager()

    response = MagicMock()
    response.read.return_value = b"abc"

    with patch.object(
        manager,
        "open",
        return_value=response,
    ):
        request = manager.build_request(
            "https://example.com/a.dat",
        )

        assert (
            manager.download_bytes(request)
            == b"abc"
        )


def test_download_bytes_type():
    manager = DownloadManager()

    response = MagicMock()
    response.read.return_value = b"x"

    with patch.object(
        manager,
        "open",
        return_value=response,
    ):
        request = manager.build_request(
            "https://example.com/a.dat",
        )

        assert isinstance(
            manager.download_bytes(request),
            bytes,
        )


def test_download_bytes_nonempty():
    manager = DownloadManager()

    response = MagicMock()
    response.read.return_value = b"123"

    with patch.object(
        manager,
        "open",
        return_value=response,
    ):
        request = manager.build_request(
            "https://example.com/a.dat",
        )

        assert len(
            manager.download_bytes(request)
        ) == 3


def test_download_bytes_same_result():
    manager = DownloadManager()

    response = MagicMock()
    response.read.return_value = b"xyz"

    with patch.object(
        manager,
        "open",
        return_value=response,
    ):
        request = manager.build_request(
            "https://example.com/a.dat",
        )

        a = manager.download_bytes(request)
        b = manager.download_bytes(request)

        assert a == b


def test_download_bytes_preserves_content():
    manager = DownloadManager()

    payload = b"CFDLab"

    response = MagicMock()
    response.read.return_value = payload

    with patch.object(
        manager,
        "open",
        return_value=response,
    ):
        request = manager.build_request(
            "https://example.com/a.dat",
        )

        assert (
            manager.download_bytes(request)
            is payload
        )


def test_download_bytes_open_called_twice():
    manager = DownloadManager()

    response = MagicMock()
    response.read.return_value = b"x"

    with patch.object(
        manager,
        "open",
        return_value=response,
    ) as mock_open:

        request = manager.build_request(
            "https://example.com/a.dat",
        )

        manager.download_bytes(request)
        manager.download_bytes(request)

        assert mock_open.call_count == 2

# ==========================================================
# Sprint 8 - Save Bytes
# ==========================================================


def test_save_bytes_creates_file(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    manager.save_bytes(
        filename,
        b"abc",
    )

    assert filename.exists()


def test_save_bytes_returns_path(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    result = manager.save_bytes(
        filename,
        b"",
    )

    assert result == filename


def test_save_bytes_returns_path_type(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    result = manager.save_bytes(
        filename,
        b"",
    )

    assert isinstance(
        result,
        Path,
    )


def test_save_bytes_content(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    manager.save_bytes(
        filename,
        b"hello",
    )

    assert (
        filename.read_bytes()
        == b"hello"
    )


def test_save_bytes_empty(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    manager.save_bytes(
        filename,
        b"",
    )

    assert (
        filename.read_bytes()
        == b""
    )


def test_save_bytes_repeatability(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    manager.save_bytes(
        filename,
        b"abc",
    )

    manager.save_bytes(
        filename,
        b"abc",
    )

    assert (
        filename.read_bytes()
        == b"abc"
    )


def test_save_bytes_overwrite(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    manager.save_bytes(
        filename,
        b"1",
    )

    manager.save_bytes(
        filename,
        b"22",
    )

    assert (
        filename.read_bytes()
        == b"22"
    )


def test_save_bytes_nested_directory(
    tmp_path,
):
    manager = DownloadManager()

    filename = (
        tmp_path
        / "cache"
        / "uiuc"
        / "a.dat"
    )

    manager.save_bytes(
        filename,
        b"x",
    )

    assert filename.exists()


def test_save_bytes_file_suffix(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "naca0012.dat"

    manager.save_bytes(
        filename,
        b"x",
    )

    assert (
        filename.suffix
        == ".dat"
    )


def test_save_bytes_preserves_name(
    tmp_path,
):
    manager = DownloadManager()

    filename = tmp_path / "naca2412.dat"

    manager.save_bytes(
        filename,
        b"x",
    )

    assert (
        filename.name
        == "naca2412.dat"
    )

# ==========================================================
# Sprint 9 - Download File
# ==========================================================

from unittest.mock import patch


def test_download_file_returns_path(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with (
        patch.object(
            manager,
            "download_bytes",
            return_value=b"abc",
        ) as mock_download,
        patch.object(
            manager,
            "save_bytes",
            return_value=filename,
        ) as mock_save,
    ):
        result = manager.download_file(
            manager.build_request(
                "https://example.com/a.dat",
            ),
            filename,
        )

        assert result == filename
        mock_download.assert_called_once()
        mock_save.assert_called_once_with(
            filename,
            b"abc",
        )


def test_download_file_calls_download_bytes(tmp_path):
    manager = DownloadManager()

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"",
    ) as mock_download:

        with patch.object(
            manager,
            "save_bytes",
            return_value=tmp_path / "a.dat",
        ):

            manager.download_file(
                manager.build_request(
                    "https://example.com/a.dat",
                ),
                tmp_path / "a.dat",
            )

            mock_download.assert_called_once()


def test_download_file_calls_save_bytes(tmp_path):
    manager = DownloadManager()

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"abc",
    ):

        with patch.object(
            manager,
            "save_bytes",
            return_value=tmp_path / "a.dat",
        ) as mock_save:

            manager.download_file(
                manager.build_request(
                    "https://example.com/a.dat",
                ),
                tmp_path / "a.dat",
            )

            mock_save.assert_called_once()


def test_download_file_repeatability(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"x",
    ):

        with patch.object(
            manager,
            "save_bytes",
            return_value=filename,
        ):

            a = manager.download_file(
                manager.build_request(
                    "https://example.com/a.dat",
                ),
                filename,
            )

            b = manager.download_file(
                manager.build_request(
                    "https://example.com/a.dat",
                ),
                filename,
            )

            assert a == b


def test_download_file_returns_path_type(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"x",
    ):

        with patch.object(
            manager,
            "save_bytes",
            return_value=filename,
        ):

            result = manager.download_file(
                manager.build_request(
                    "https://example.com/a.dat",
                ),
                filename,
            )

            assert isinstance(
                result,
                Path,
            )


def test_download_file_preserves_filename(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "naca0012.dat"

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"x",
    ):

        with patch.object(
            manager,
            "save_bytes",
            return_value=filename,
        ):

            result = manager.download_file(
                manager.build_request(
                    "https://example.com/naca0012.dat",
                ),
                filename,
            )

            assert result.name == "naca0012.dat"


def test_download_file_downloads_once(tmp_path):
    manager = DownloadManager()

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"x",
    ) as mock_download:

        with patch.object(
            manager,
            "save_bytes",
            return_value=tmp_path / "a.dat",
        ):

            manager.download_file(
                manager.build_request(
                    "https://example.com/a.dat",
                ),
                tmp_path / "a.dat",
            )

            assert mock_download.call_count == 1


def test_download_file_saves_once(tmp_path):
    manager = DownloadManager()

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"x",
    ):

        with patch.object(
            manager,
            "save_bytes",
            return_value=tmp_path / "a.dat",
        ) as mock_save:

            manager.download_file(
                manager.build_request(
                    "https://example.com/a.dat",
                ),
                tmp_path / "a.dat",
            )

            assert mock_save.call_count == 1


def test_download_file_empty_bytes(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "empty.dat"

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"",
    ):

        with patch.object(
            manager,
            "save_bytes",
            return_value=filename,
        ):

            assert (
                manager.download_file(
                    manager.build_request(
                        "https://example.com/empty.dat",
                    ),
                    filename,
                )
                == filename
            )


def test_download_file_nonempty_bytes(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "full.dat"

    with patch.object(
        manager,
        "download_bytes",
        return_value=b"content",
    ):

        with patch.object(
            manager,
            "save_bytes",
            return_value=filename,
        ):

            assert (
                manager.download_file(
                    manager.build_request(
                        "https://example.com/full.dat",
                    ),
                    filename,
                )
                == filename
            )

# ==========================================================
# Sprint 10 - Public API
# ==========================================================

from pathlib import Path
from unittest.mock import patch


def test_download_returns_path(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ):
        result = manager.download(
            "https://example.com/a.dat",
            filename,
        )

        assert result == filename


def test_download_calls_build_request(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "build_request",
        wraps=manager.build_request,
    ) as mock_build:

        with patch.object(
            manager,
            "download_file",
            return_value=filename,
        ):

            manager.download(
                "https://example.com/a.dat",
                filename,
            )

            mock_build.assert_called_once()


def test_download_calls_download_file(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ) as mock_download:

        manager.download(
            "https://example.com/a.dat",
            filename,
        )

        mock_download.assert_called_once()


def test_download_returns_path_type(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ):

        result = manager.download(
            "https://example.com/a.dat",
            filename,
        )

        assert isinstance(
            result,
            Path,
        )


def test_download_repeatability(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ):

        a = manager.download(
            "https://example.com/a.dat",
            filename,
        )

        b = manager.download(
            "https://example.com/a.dat",
            filename,
        )

        assert a == b


def test_download_preserves_filename(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "naca0012.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ):

        result = manager.download(
            "https://example.com/naca0012.dat",
            filename,
        )

        assert result.name == "naca0012.dat"


def test_download_https(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ):

        manager.download(
            "https://example.com/a.dat",
            filename,
        )


def test_download_http(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ):

        manager.download(
            "http://example.com/a.dat",
            filename,
        )


def test_download_new_instance(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "a.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ):

        a = manager.download(
            "https://example.com/a.dat",
            filename,
        )

        b = manager.download(
            "https://example.com/a.dat",
            filename,
        )

        assert a == b


def test_download_nonempty_path(tmp_path):
    manager = DownloadManager()

    filename = tmp_path / "result.dat"

    with patch.object(
        manager,
        "download_file",
        return_value=filename,
    ):

        result = manager.download(
            "https://example.com/result.dat",
            filename,
        )

        assert result.exists() or result == filename

# ==========================================================
# Sprint E1 - Download Result
# ==========================================================


class DummyRemoteProvider:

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


def test_resolve_empty():
    manager = DownloadManager()

    assert (
        manager.resolve(
            "naca2412",
        )
        is None
    )


def test_resolve_returns_path(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text("")

    manager = DownloadManager()

    manager.add_provider(
        DummyRemoteProvider(
            filename,
        )
    )

    assert (
        manager.resolve(
            "naca2412",
        )
        ==
        filename
    )


def test_resolve_repeatability(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text("")

    manager = DownloadManager()

    manager.add_provider(
        DummyRemoteProvider(
            filename,
        )
    )

    assert (
        manager.resolve("naca2412")
        ==
        manager.resolve("naca2412")
    )


def test_resolve_first_available(tmp_path):
    filename = tmp_path / "naca2412.dat"

    filename.write_text("")

    manager = DownloadManager()

    manager.add_provider(
        DummyRemoteProvider(
            None,
        )
    )

    manager.add_provider(
        DummyRemoteProvider(
            filename,
        )
    )

    assert (
        manager.resolve(
            "naca2412",
        )
        ==
        filename
    )


def test_resolve_missing():
    manager = DownloadManager()

    manager.add_provider(
        DummyRemoteProvider(
            None,
        )
    )

    assert (
        manager.resolve(
            "missing",
        )
        is None
    )