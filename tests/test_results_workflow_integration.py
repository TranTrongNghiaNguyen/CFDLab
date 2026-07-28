from cfdlab.application import (
    ExecutionContext,
    ResultsStepHandler,
    ResultsStepService,
    SimulationService,
    StepRegistry,
    WorkflowExecutor,
)
from cfdlab.backends import BackendRegistry
from cfdlab.case import CaseFactory, CaseManager
from cfdlab.workflow import WorkflowFactory
from cfdlab.workflow.model import CFDWorkflow
from cfdlab.project import ProjectFactory


class DummyBackend:

    @property
    def name(self):
        return "su2"

    def __init__(self):
        self.results_called = False

    def write_case(self, case):
        pass

    def run(self, case):
        pass

    def read_results(self, case):
        self.results_called = True
        return {"pressure": 101325}


def test_workflow_executes_results_step():

    manager = CaseManager()

    registry = BackendRegistry()

    backend = DummyBackend()

    registry.register(backend)

    simulation = SimulationService(
        case_manager=manager,
        registry=registry,
    )

    handler = ResultsStepHandler(
        ResultsStepService(simulation)
    )

    step_registry = StepRegistry()

    step_registry.register(
        "results",
        handler,
    )

    executor = WorkflowExecutor(step_registry)

    case = CaseFactory.create("Airfoil")

    manager._repository.add(case)

    workflow = CFDWorkflow(
        name="Results Workflow",
    )

    workflow.add_step("results")

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id=case.id,
    )

    executor.execute(
        workflow,
        context,
    )

    assert backend.results_called

    assert workflow.status == "completed"