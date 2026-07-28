"""Workflow handler for mesh step."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.mesh_step_service import MeshStepService
from cfdlab.application.step_handler import StepHandler


class MeshStepHandler(StepHandler):

    def __init__(self, service: MeshStepService) -> None:
        self._service = service

    def execute(self, context: ExecutionContext) -> None:
        self._service.execute(context)