from cfdlab.solver import SolverProvider
from cfdlab.solver.capability import SolverCapability


class DummySolverProvider(SolverProvider):

    _CAPABILITIES = frozenset({
        SolverCapability.SOLVE,
    })

    @property
    def name(self):
        return "dummy"

    def write_case(self, case):
        case["written"] = True

    def run(self, case):
        case["ran"] = True

    def read_results(self, case):
        return {"status": "ok"}


    def test_provider_name():

        provider = DummySolverProvider()

        assert provider.name == "dummy"


    def test_write_case():

        provider = DummySolverProvider()

        case = {}

        provider.write_case(case)

        assert case["written"] is True


    def test_run():

        provider = DummySolverProvider()

        case = {}

        provider.run(case)

        assert case["ran"] is True


    def test_read_results():

        provider = DummySolverProvider()

        results = provider.read_results({})

        assert results["status"] == "ok"


    def available(self) -> bool:
        return True


    def test_supports_solve():
        provider = DummySolverProvider()

        assert provider.supports(SolverCapability.SOLVE)


    def test_does_not_support_unknown_capability():
        provider = DummySolverProvider()

        class DummyCapability:
            pass

        assert not provider.supports(DummyCapability())


    def test_supports_solve():
        provider = DummySolverProvider()

        assert provider.supports(SolverCapability.SOLVE)


    def test_capabilities_are_frozenset():
        assert isinstance(
            DummySolverProvider._CAPABILITIES,
            frozenset,
        )


    def test_supports_returns_bool():
        provider = DummySolverProvider()

        assert provider.supports(
            SolverCapability.SOLVE,
        ) is True