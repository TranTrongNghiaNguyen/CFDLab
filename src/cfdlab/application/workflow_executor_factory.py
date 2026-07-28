"""Workflow executor factory."""

from __future__ import annotations

from cfdlab.application.geometry_step_handler import GeometryStepHandler
from cfdlab.application.geometry_step_service import GeometryStepService
from cfdlab.application.mesh_generation_service import MeshGenerationService
from cfdlab.application.mesh_step_handler import MeshStepHandler
from cfdlab.application.mesh_step_service import MeshStepService
from cfdlab.application.results_step_handler import ResultsStepHandler
from cfdlab.application.results_step_service import ResultsStepService
from cfdlab.application.simulation_service import SimulationService
from cfdlab.application.solve_step_handler import SolveStepHandler
from cfdlab.application.solve_step_service import SolveStepService
from cfdlab.application.step_registry import StepRegistry
from cfdlab.application.workflow_executor import WorkflowExecutor

from cfdlab.backends.registry import BackendRegistry
from cfdlab.case.manager import CaseManager
from cfdlab.geometry.manager import GeometryManager
from cfdlab.mesh.manager import MeshManager
from cfdlab.mesh.provider import MeshProvider

from cfdlab.mesh.provider import MeshProvider
from cfdlab.geometry.repository import GeometryRepository
from cfdlab.mesh.repository import MeshRepository


class WorkflowExecutorFactory:
    """Factory for creating workflow executors."""

    @staticmethod
    def create(
        case_manager: CaseManager,
        backend_registry: BackendRegistry,
        geometry_manager: GeometryManager,
        mesh_manager: MeshManager,
        mesh_provider: MeshProvider,
    ) -> WorkflowExecutor:
        """Create a workflow executor with the default registry."""

        if case_manager is None:
            raise ValueError("case_manager is required.")

        if backend_registry is None:
            raise ValueError("backend_registry is required.")

        if geometry_manager is None:
            raise ValueError("geometry_manager is required.")

        if mesh_manager is None:
            raise ValueError("mesh_manager is required.")

        if mesh_provider is None:
            raise ValueError("mesh_provider is required.")

        simulation_service = SimulationService(
            case_manager=case_manager,
            registry=backend_registry,
        )

        registry = StepRegistry()

        geometry_step = GeometryStepService(
            geometry_manager,
        )

        registry.register(
            "geometry",
            GeometryStepHandler(
                geometry_step,
            ),
        )

        mesh_generation = MeshGenerationService(
            provider=mesh_provider,
            manager=mesh_manager,
        )

        mesh_step = MeshStepService(
            mesh_generation,
        )

        registry.register(
            "mesh",
            MeshStepHandler(
                mesh_step,
            ),
        )

        registry.register(
            "solve",
            SolveStepHandler(
                SolveStepService(
                    simulation_service,
                ),
            ),
        )

        registry.register(
            "results",
            ResultsStepHandler(
                ResultsStepService(
                    simulation_service,
                ),
            ),
        )

        return WorkflowExecutor(registry)