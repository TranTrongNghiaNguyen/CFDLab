"""Tests for workflow executor factory."""

from cfdlab.application import (
    ExecutionContext,
    WorkflowExecutorFactory,
)
from cfdlab.backends.registry import BackendRegistry
from cfdlab.case import CaseFactory
from cfdlab.case.manager import CaseManager
from cfdlab.workflow import WorkflowFactory
from cfdlab.geometry import GeometryManager
from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.gmsh_provider import GmshProvider
from cfdlab.mesh.repository import MeshRepository
from cfdlab.geometry.repository import GeometryRepository
from cfdlab.project import ProjectFactory
from cfdlab.geometry.primitives.box import Box
from cfdlab.workflow.model import CFDWorkflow


class DummyBackend:

    @property
    def name(self):
        return "su2"

    def write_case(self, case):
        pass

    def run(self, case):
        pass

    def read_results(self, case):
        return None


def test_create_executor():

    case_manager = CaseManager()

    backend_registry = BackendRegistry()
    backend_registry.register(DummyBackend())

    geometry_manager = GeometryManager(
        GeometryRepository(),
    )

    executor = WorkflowExecutorFactory.create(
        case_manager=case_manager,
        backend_registry=backend_registry,
        geometry_manager=geometry_manager,
        mesh_manager=MeshManager(
            MeshRepository(),
        ),
        mesh_provider=GmshProvider(),
    )

    case = CaseFactory.create("Airfoil")
    case_manager._repository.add(case)

    workflow = CFDWorkflow(
        name="Default",
    )

    workflow.add_step("geometry")
    workflow.add_step("mesh")
    workflow.add_step("results")

    project = ProjectFactory.create("Test Project")

    geometry = Box(
        name="box",
        length=1.0,
        width=1.0,
        height=1.0,
    )

    geometry_manager.add(geometry)

    project.geometry_id = geometry.name

    context = ExecutionContext(
        project=project,
        case_id=case.id,
    )

    steps = executor.execute(
        workflow,
        context,
    )

    assert steps == [
        "geometry",
        "mesh",
        "results",
    ]