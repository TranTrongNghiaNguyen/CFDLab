from cfdlab.application import (
    ExecutionContext,
    MeshService,
    MeshStepHandler,
    MeshStepService,
    StepRegistry,
    WorkflowExecutor,
)
from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.repository import MeshRepository
from cfdlab.workflow import WorkflowFactory
from cfdlab.workflow.model import CFDWorkflow
from cfdlab.project import ProjectFactory
from cfdlab.geometry.primitives.box import Box
from cfdlab.application import MeshGenerationService
from cfdlab.mesh.gmsh_provider import GmshProvider


def test_mesh_workflow():

    mesh_manager = MeshManager(
        MeshRepository(),
    )

    generation = MeshGenerationService(
        provider=GmshProvider(),
        manager=mesh_manager,
    )

    registry = StepRegistry()

    registry.register(
        "mesh",
        MeshStepHandler(
            MeshStepService(generation)
        ),
    )

    executor = WorkflowExecutor(registry)

    workflow = CFDWorkflow(
        name="Mesh Workflow",
    )

    workflow.add_step("mesh")

    project = ProjectFactory.create("Test Project")

    context = ExecutionContext(
        project=project,
        case_id="case",
    )

    geometry = Box(
        name="box",
        length=1.0,
        width=1.0,
        height=1.0,
    )

    project.import_geometry(geometry.name)

    context.geometry = geometry


    steps = executor.execute(
        workflow,
        context,
    )
    
    assert steps == ["mesh"]