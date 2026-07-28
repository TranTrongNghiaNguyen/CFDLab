from cfdlab.application import (
    ExecutionContext,
    MeshService,
    MeshStepService,
)
from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.repository import MeshRepository
from cfdlab.project import ProjectFactory
from cfdlab.geometry.primitives.box import Box
from cfdlab.application import MeshGenerationService
from cfdlab.mesh.gmsh_provider import GmshProvider


def test_mesh_step_executes():

    mesh_manager = MeshManager(
        MeshRepository(),
    )

    generation = MeshGenerationService(
        provider=GmshProvider(),
        manager=mesh_manager,
    )

    service = MeshStepService(generation)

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

    service.execute(context)