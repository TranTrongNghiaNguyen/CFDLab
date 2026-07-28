"""Tests for MeshProvider contract."""

import pytest

from cfdlab.mesh.capability import MeshCapability
from cfdlab.mesh.provider import MeshProvider


class DummyMeshProvider(MeshProvider):
    """Minimal MeshProvider implementation for contract tests."""

    _CAPABILITIES = frozenset({
        MeshCapability.GENERATE,
    })

    @property
    def name(self) -> str:
        return "dummy"

    def available(self) -> bool:
        return True

    def generate_from_geometry(
        self,
        geometry,
        options=None,
    ):
        return "mesh"


def test_generate_delegates_to_generate_from_geometry():
    provider = DummyMeshProvider()

    assert provider.generate(None) == "mesh"


def test_supports_generate():
    provider = DummyMeshProvider()

    assert provider.supports(MeshCapability.GENERATE)