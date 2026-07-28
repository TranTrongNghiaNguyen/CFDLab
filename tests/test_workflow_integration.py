"""Integration tests for workflow execution."""

from cfdlab.application import (
    ExecutionContext,
    WorkflowExecutorFactory,
)
from cfdlab.backends import BackendRegistry
from cfdlab.case import CaseFactory, CaseManager
from cfdlab.geometry import GeometryManager
from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.gmsh_provider import GmshProvider
from cfdlab.mesh.repository import MeshRepository
from cfdlab.project import ProjectFactory
from cfdlab.geometry.repository import GeometryRepository
from cfdlab.workflow.model import CFDWorkflow


class DummyBackend:
    """Dummy backend for integration testing."""

    def __init__(self) -> None:
        self.called = False
        self.case = None

    @property
    def name(self) -> str:
        return "su2"

    def write_case(self, case) -> None:
        pass

    def run(self, case) -> None:
        self.called = True
        self.case = case

    def read_results(self, case):
        return None


def test_workflow_executes_solver_step():

    case_manager = CaseManager()

    backend_registry = BackendRegistry()

    backend = DummyBackend()

    backend_registry.register(backend)

    executor = WorkflowExecutorFactory.create(
        case_manager=case_manager,
        backend_registry=backend_registry,
        geometry_manager=GeometryManager(
            GeometryRepository(),
        ),
        mesh_manager=MeshManager(MeshRepository()),
        mesh_provider=GmshProvider(),
    )

    case = CaseFactory.create("Airfoil")

    case_manager._repository.add(case)

    from cfdlab.workflow import WorkflowFactory

    workflow = CFDWorkflow(
        name="Solver Workflow",
    )

    workflow.add_step("solve")

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id=case.id,
    )

    executor.execute(
        workflow,
        context,
    )

    assert backend.called

    assert backend.case is case

    assert workflow.status == "completed"