"""Tests for Gmsh provider."""

from cfdlab.mesh.capability import MeshCapability
from cfdlab.mesh.gmsh_provider import GmshProvider


def test_import_gmsh_provider():
    assert GmshProvider is not None


def test_gmsh_provider_name():
    provider = GmshProvider()

    assert provider.name == "gmsh"


def test_gmsh_provider_supports_generate():
    provider = GmshProvider()

    assert provider.supports(MeshCapability.GENERATE)