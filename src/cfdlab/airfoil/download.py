"""
Airfoil download manager.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request
from urllib.request import urlopen


class DownloadManager:
    """
    Download airfoils from remote providers.
    """

    def __init__(self):
        self.providers = []

    def build_url(
        self,
        base_url: str,
        filename: str,
    ) -> str:
        return urljoin(
            base_url.rstrip("/") + "/",
            filename,
        )

    def validate_url(
        self,
        url: str,
    ) -> bool:
        """
        Validate a download URL.
        """
        return (
            url.startswith("http://")
            or url.startswith("https://")
        )
    
    def ensure_directory(
        self,
        directory: str | Path,
    ) -> Path:
        """
        Ensure a directory exists.
        """
        directory = Path(directory)
        directory.mkdir(
            parents=True,
            exist_ok=True,
        )
        return directory

    def target_path(
        self,
        directory: str | Path,
        filename: str,
    ) -> Path:
        """
        Build the target file path.
        """
        return self.ensure_directory(
            directory,
        ) / filename
    
    def build_request(
        self,
        url: str,
    ) -> Request:
        """
        Build an HTTP request.
        """
        return Request(
            url=url,
            headers={
                "User-Agent": "CFDLab/1.0",
            },
        )
    
    def open(
        self,
        request: Request,
    ):
        """
        Open an HTTP request.

        This method is intentionally separated so it
        can be mocked during testing.
        """
        return urlopen(request)
    
    def download_bytes(
        self,
        request: Request,
    ) -> bytes:
        """
        Download raw bytes.
        """
        response = self.open(request)

        return response.read()
    
    def save_bytes(
        self,
        filename: str | Path,
        data: bytes,
    ) -> Path:
        """
        Save bytes to a file.
        """
        filename = Path(filename)

        filename.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        filename.write_bytes(data)

        return filename
    
    def download_file(
        self,
        request: Request,
        filename: str | Path,
    ) -> Path:
        """
        Download a file to disk.
        """
        data = self.download_bytes(request)

        return self.save_bytes(
            filename,
            data,
        )
    
    def download(
        self,
        url: str,
        filename: str | Path,
    ) -> Path:
        """
        Download a URL to a local file.
        """
        request = self.build_request(
            url,
        )

        return self.download_file(
            request,
            filename,
        )
    
    def resolve(
        self,
        name: str,
    ):
        """
        Resolve an airfoil from registered remote providers.
        """

        for provider in self.providers:

            filename = provider.resolve(
                name,
            )

            if filename is not None:
                return filename

        return None
    
    def add_provider(
        self,
        provider,
    ):
        """
        Register a remote provider.
        """
        self.providers.append(provider)