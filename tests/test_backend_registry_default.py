from cfdlab.backends import BackendRegistry


def test_default_registry_contains_su2_without_su2_installed(monkeypatch):
    # The two tests below passed only because this machine happens to have
    # SU2_CFD on PATH; on a runner without it, registration failed and the
    # registry came up empty. Emptying PATH here pins the behaviour, so the
    # regression cannot come back unnoticed on a developer machine that has SU2.
    monkeypatch.setenv("PATH", "")
    monkeypatch.delenv("SU2_HOME", raising=False)

    assert "su2" in BackendRegistry().names()


def test_default_registry_contains_su2():

    registry = BackendRegistry()

    assert "su2" in registry.names()


def test_default_registry_returns_su2():

    registry = BackendRegistry()

    backend = registry.get("su2")

    assert backend.name == "su2"