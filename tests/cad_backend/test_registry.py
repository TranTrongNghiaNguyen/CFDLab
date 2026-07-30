# tests/cad_backend/test_registry.py

from cfdlab.cad_backend.registry import CADBackendRegistry
from cfdlab.cad_backend.build123d.backend import Build123dBackend
from cfdlab.cad_backend.build123d.session import Build123dSession


def test_register_backend():

    registry = CADBackendRegistry()

    backend = Build123dBackend()

    registry.register(backend)

    assert registry.get("build123d") is backend


def test_create_session():

    registry = CADBackendRegistry()

    backend = Build123dBackend()

    registry.register(backend)

    session = registry.create_session("build123d")

    assert isinstance(session, Build123dSession)


def test_registry_case_insensitive():

    registry = CADBackendRegistry()

    backend = Build123dBackend()

    registry.register(backend)

    assert registry.get("BUILD123D") is backend
    assert registry.get("Build123D") is backend
    assert registry.get("build123d") is backend