"""
Airfoil cache manager.
"""

import json

from pathlib import Path


class CacheManager:
    """
    Manage cached airfoil datasets.
    """

    SCHEMA_VERSION = 1

    def __init__(
        self,
        root: str | Path = ".cache",
    ):
        self.root = Path(root)

        self.root.mkdir(
            parents=True,
            exist_ok=True,
        )

    def provider_path(
        self,
        provider: str,
    ) -> Path:
        """
        Return the cache directory for a provider.
        """
        path = self.root / provider

        path.mkdir(
            parents=True,
            exist_ok=True,
        )

        return path

    def metadata_path(
        self,
        provider: str,
    ) -> Path:
        """
        Return the metadata file path.
        """
        return (
            self.provider_path(provider)
            / "metadata.json"
        )

    def file_path(
        self,
        provider: str,
        filename: str,
    ) -> Path:
        """
        Return the cached file path.
        """
        return (
            self.provider_path(provider)
            / filename
        )
    
    def create_metadata(
        self,
        provider: str,
    ) -> dict:
        """
        Create default metadata for a provider.
        """
        metadata = {
            "schema": self.SCHEMA_VERSION,
            "provider": provider,
            "updated": None,
            "files": {},
        }

        self.metadata_path(
            provider,
        ).write_text(
            json.dumps(
                metadata,
                indent=4,
            )
        )

        return metadata
    
    def load_metadata(
        self,
        provider: str,
    ) -> dict:
        """
        Load provider metadata.
        """
        path = self.metadata_path(
            provider,
        )

        if not path.exists():
            return self.create_metadata(
                provider,
            )

        return json.loads(
            path.read_text()
        )
    
    def save_metadata(
        self,
        provider: str,
        metadata: dict,
    ) -> Path:
        """
        Save provider metadata.
        """
        path = self.metadata_path(
            provider,
        )

        path.write_text(
            json.dumps(
                metadata,
                indent=4,
            )
        )

        return path
    
    def register_file(
        self,
        provider: str,
        filename: str,
        *,
        size: int | None = None,
        sha256: str | None = None,
        source_url: str | None = None,
        downloaded: str | None = None,
    ) -> dict:
        """
        Register a cached file.
        """
        metadata = self.load_metadata(provider)

        metadata["files"][filename] = {
            "cached": True,
            "size": size,
            "sha256": sha256,
            "downloaded": downloaded,
            "source_url": source_url,
        }

        self.save_metadata(
            provider,
            metadata,
        )

        return metadata
    
    def is_registered(
        self,
        provider: str,
        filename: str,
    ) -> bool:
        """
        Check whether a file is registered.
        """
        metadata = self.load_metadata(
            provider,
        )

        return (
            filename
            in metadata["files"]
        )
    
    def unregister_file(
        self,
        provider: str,
        filename: str,
    ) -> dict:
        """
        Remove a file from the registry.
        """
        metadata = self.load_metadata(
            provider,
        )

        metadata["files"].pop(
            filename,
            None,
        )

        self.save_metadata(
            provider,
            metadata,
        )

        return metadata
    
    def file_count(
        self,
        provider: str,
    ) -> int:
        """
        Return number of cached files.
        """
        metadata = self.load_metadata(
            provider,
        )

        return len(
            metadata["files"]
        )