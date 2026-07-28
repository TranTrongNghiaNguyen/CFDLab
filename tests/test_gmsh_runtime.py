import importlib.util

import pytest


@pytest.mark.skipif(
    importlib.util.find_spec("gmsh") is None,
    reason="gmsh Python package is not installed",
)
def test_gmsh_python_api_available():

    import gmsh

    gmsh.initialize()

    try:
        assert gmsh.isInitialized()
    finally:
        gmsh.finalize()