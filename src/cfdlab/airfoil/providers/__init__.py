"""
Airfoil provider managers.
"""

from .provider import DatasetProvider
from .filesystem import FileSystemProvider

from .uiuc import UIUCProvider
from .local import LocalFolderProvider
from .g2aero import G2AeroProvider
from .nasa import NASAProvider
from .airfoiltools import AirfoilToolsProvider
from .user import UserProvider

__all__ = [
    "DatasetProvider",
    "FileSystemProvider",
    "UIUCProvider",
    "LocalFolderProvider",
    "G2AeroProvider",
    "NASAProvider",
    "AirfoilToolsProvider",
    "UserProvider",
]