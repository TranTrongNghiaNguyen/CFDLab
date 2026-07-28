from cfdlab.application import SimulationService
from cfdlab.backends import BackendRegistry
from cfdlab.case import CaseFactory, CaseManager


class DummyBackend:
    def __init__(self):

        self.called = False
        self.case = None

    @property
    def name(self):

        return "su2"

    def write_case(self, case):

        pass

    def run(self, case):

        self.called = True
        self.case = case

    def read_results(self, case):
        return {"cl": 0.53}


def create_service() -> SimulationService:

    return SimulationService(
        case_manager=CaseManager(),
        registry=BackendRegistry(),
    )


def test_run_case():

    service = create_service()

    case = CaseFactory.create("Airfoil")

    service.case_manager._repository.add(case)

    backend = DummyBackend()

    service.registry.clear()
    service.registry.register(backend)

    service.run_case(case.id)

    assert backend.called
    assert backend.case is case


def test_run_missing_case():

    service = create_service()

    try:

        service.run_case("missing")

    except ValueError:

        return

    assert False


def test_read_results():

    service = create_service()

    case = CaseFactory.create("Airfoil")

    service.case_manager._repository.add(case)

    backend = DummyBackend()

    service.registry.clear()
    service.registry.register(backend)

    results = service.read_results(case.id)

    assert results == {"cl": 0.53}