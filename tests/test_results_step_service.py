from cfdlab.application import (
    ExecutionContext,
    ResultsStepService,
    SimulationService,
)
from cfdlab.backends import BackendRegistry
from cfdlab.case import CaseFactory, CaseManager
from cfdlab.project import ProjectFactory


class DummyBackend:

    @property
    def name(self):
        return "su2"

    def __init__(self):
        self.called = False

    def write_case(self, case):
        pass

    def run(self, case):
        pass

    def read_results(self, case):
        self.called = True
        return {"cl": 0.53}


def test_results_step_reads_results():

    manager = CaseManager()
    registry = BackendRegistry()

    backend = DummyBackend()

    registry.register(backend)

    service = SimulationService(
        case_manager=manager,
        registry=registry,
    )

    case = CaseFactory.create("Airfoil")

    manager._repository.add(case)

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id=case.id,
    )

    results = ResultsStepService(service).execute(context)

    assert backend.called
    assert results == {"cl": 0.53}