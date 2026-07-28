"""Project application service."""

from __future__ import annotations

from cfdlab.case.manager import CaseManager
from cfdlab.case.model import CFDCase
from cfdlab.project.manager import ProjectManager
from cfdlab.project.model import CFDProject
from cfdlab.application.workflow_executor import WorkflowExecutor
from cfdlab.application.execution_context import ExecutionContext
from cfdlab.workflow.manager import WorkflowManager
from cfdlab.workflow.model import CFDWorkflow
from cfdlab.backends import BackendRegistry
from cfdlab.application.workflow_executor_factory import (
            WorkflowExecutorFactory,
        )


class ProjectService:
    """Application service for project use cases."""

    def __init__(
        self,
        workflow_executor: WorkflowExecutor | None = None,
        backend_registry: BackendRegistry | None = None,
        project_manager: ProjectManager | None = None,
        case_manager: CaseManager | None = None,
        workflow_manager: WorkflowManager | None = None,
    ) -> None:

        #
        # Core managers
        #
        self._projects = (
            project_manager
            or ProjectManager()
        )

        self._cases = (
            case_manager
            or CaseManager()
        )

        self._workflows = (
            workflow_manager
            or WorkflowManager()
        )

        self._backend_registry = (
            backend_registry
            or BackendRegistry()
        )

        #
        # Workflow executor
        #
        self._workflow = workflow_executor

    def _require_project(
        self,
        project_id: str,
    ) -> CFDProject:
        """
        Return an existing project.

        Raises
        ------
        ValueError
            If the project does not exist.
        """

        project = self._projects.get_project(project_id)

        if project is None:
            raise ValueError(
                f"Project '{project_id}' does not exist."
            )

        return project

    def _require_case(
        self,
        case_id: str,
    ) -> CFDCase:
        """
        Return an existing CFD case.

        Raises
        ------
        ValueError
            If the case does not exist.
        """

        case = self._cases.get_case(case_id)

        if case is None:
            raise ValueError(
                f"Case '{case_id}' does not exist."
            )

        return case

    def _require_workflow(
        self,
        workflow_id: str,
    ) -> CFDWorkflow:
        """Return an existing workflow."""

        workflow = self._workflows.get_workflow(workflow_id)

        if workflow is None:
            raise ValueError(
                f"Workflow '{workflow_id}' does not exist."
            )

        return workflow

    def _create_context(
        self,
        project: CFDProject,
        case: CFDCase,
    ) -> ExecutionContext:
        """
        Create the execution context shared by workflow steps.

        Only transient workflow state belongs in the execution context.
        Long-lived engineering objects remain inside the project aggregate.
        """

        return ExecutionContext(
            project=project,
            case_id=case.id,
        )

    def _execute_workflow_until(
        self,
        project_id: str,
        case_id: str,
        until: str,
    ) -> None:
        """
        Execute a project workflow until a given step.
        """

        project = self._require_project(project_id)

        case = self._require_case(case_id)

        if case.project_id != project.id:
            raise ValueError(
                f"Case '{case_id}' does not belong to project '{project_id}'."
            )

        if project.workflow_id is None:
            raise ValueError(
                "Project has no workflow."
            )

        if self._workflow is None:
            raise RuntimeError(
                "No WorkflowExecutor has been configured."
            )

        workflow = self._require_workflow(
            project.workflow_id,
        )

        context = self._create_context(
            project=project,
            case=case,
        )

        self._workflow.execute(
            workflow,
            context,
            until=until,
        )

    def create_project(
        self,
        name: str,
    ) -> CFDProject:
        """Create a project and its workflow."""

        project = self._projects.create_project(name)

        workflow = self._workflows.create_workflow(
            f"{name} Workflow",
        )

        workflow.attach_project(project.id)
        
        project.set_workflow(workflow.id)

        return project

    def get_project(self, project_id: str) -> CFDProject | None:
        """Get a project."""

        return self._projects.get_project(project_id)

    def assign_geometry(
        self,
        project_id: str,
        geometry_id: str,
    ) -> None:
        """Assign a geometry to a project."""

        project = self._require_project(project_id)

        project.assign_geometry(geometry_id)

    def assign_mesh(
        self,
        project_id: str,
        mesh_id: str,
    ) -> None:
        """Assign a mesh to a project."""

        project = self._require_project(project_id)

        project.assign_mesh(mesh_id)

    def generate_mesh(
        self,
        project_id: str,
        case_id: str,
    ) -> None:
        """
        Generate a mesh for a project case.
        """

        project = self._require_project(project_id)

        if project.geometry_id is None:
            raise ValueError(
                "Project has no geometry assigned."
            )

        self._execute_workflow_until(
            project_id,
            case_id,
            "mesh",
        )

    def assign_physics(
        self,
        project_id: str,
        physics_id: str,
    ) -> None:
        """Assign physics to a project."""

        project = self._require_project(project_id)

        project.assign_physics(physics_id)

    def assign_solver(
        self,
        project_id: str,
        solver_id: str,
    ) -> None:
        """Assign a solver to a project."""

        project = self._require_project(project_id)

        project.assign_solver(solver_id)

    def validate_project(
        self,
        project_id: str,
    ) -> dict[str, object]:
        """
        Validate that a project is ready for workflow execution.
        """

        project = self._require_project(project_id)

        missing: list[str] = []

        if project.geometry_id is None:
            missing.append("geometry")

        if project.mesh_id is None:
            missing.append("mesh")

        if project.physics_id is None:
            missing.append("physics")

        if project.solver_id is None:
            missing.append("solver")

        return {
            "valid": len(missing) == 0,
            "missing": missing,
        }

    def create_case(
        self,
        project_id: str,
        name: str,
    ) -> CFDCase:
        """Create a case belonging to a project."""

        project = self._require_project(project_id)

        case = self._cases.create_case(name)

        case.project_id = project.id

        project.add_case(case.id)

        return case

    def list_cases(
        self,
        project_id: str,
    ) -> list[CFDCase]:
        """List cases belonging to a project."""

        return [
            case
            for case in self._cases.list_cases()
            if case.project_id == project_id
        ]

    def remove_case(
        self,
        project_id: str,
        case_id: str,
    ) -> None:
        """Remove a case from a project."""

        project = self._require_project(project_id)

        case = self._cases.get_case(case_id)

        if case is None:
            raise ValueError(
                f"Case '{case_id}' does not exist."
            )

        if case.project_id != project.id:
            raise ValueError(
                f"Case '{case_id}' does not belong to project '{project_id}'."
            )

        project.remove_case(case.id)

        self._cases.delete_case(case.id)