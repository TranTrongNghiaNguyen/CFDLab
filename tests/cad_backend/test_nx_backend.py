from cfdlab.cad_backend.registry import CADBackendRegistry
from cfdlab.cad_backend.nx.backend import NXBackend


def test_register_backend():

    backend = NXBackend()

    CADBackendRegistry.register(
        backend,
    )

    assert (
        CADBackendRegistry.get("nx")
        is backend
    )


def test_registry_case_insensitive():

    backend = NXBackend()

    CADBackendRegistry.register(
        backend,
    )

    assert (
        CADBackendRegistry.get("NX")
        is backend
    )