"""
Project paths for CFDLab.
"""

from pathlib import Path

# Thư mục gốc của package cfdlab
PACKAGE_DIR = Path(__file__).resolve().parent.parent

# Thư mục gốc của project CFDLab
PROJECT_ROOT = PACKAGE_DIR.parent.parent

# Một số thư mục chuẩn
SRC_DIR = PROJECT_ROOT / "src"
DOCS_DIR = PROJECT_ROOT / "docs"
DATA_DIR = PROJECT_ROOT / "data"
EXAMPLES_DIR = PROJECT_ROOT / "examples"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
TESTS_DIR = PROJECT_ROOT / "tests"
TOOLS_DIR = PROJECT_ROOT / "tools"
INSTALL_DIR = PROJECT_ROOT / "install"
TEMPLATES_DIR = PROJECT_ROOT / "templates"
