from cfdlab.backends import BackendRegistry


def test_default_registry_contains_su2():

    registry = BackendRegistry()

    assert "su2" in registry.names()


def test_default_registry_returns_su2():

    registry = BackendRegistry()

    backend = registry.get("su2")

    assert backend.name == "su2"