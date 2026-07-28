"""Tests for CGNS provider."""


def test_import_cgns_provider() -> None:
    """CGNSProvider should be importable."""

    from cfdlab.mesh.cgns_provider import CGNSProvider

    assert CGNSProvider is not None