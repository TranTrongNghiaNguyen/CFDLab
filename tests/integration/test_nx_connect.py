import pytest

pytest.importorskip(
    "NXOpen",
    reason="Siemens NX is not available",
)

from cfdlab.cad_backend.nx.backend import NXBackend


@pytest.mark.integration
def test_connect_real_nx():

    backend = NXBackend()

    session = backend.create_session()

    assert session.root is not None


@pytest.mark.integration
def test_resolve_features():

    backend = NXBackend()

    session = backend.create_session()

    features = session.resolve(
        "Features",
    )

    assert features is not None


@pytest.mark.integration
def test_resolve_bodies():

    backend = NXBackend()

    session = backend.create_session()

    bodies = session.resolve(
        "Bodies",
    )

    assert bodies is not None