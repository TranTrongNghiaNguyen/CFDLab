"""Geometry workflow step handler."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.step_handler import StepHandler
from cfdlab.application.geometry_step_service import (
    GeometryStepService,
)


class GeometryStepHandler(StepHandler):

    def __init__(
        self,
        service: GeometryStepService,
    ):
        self._service = service

    def execute(
        self,
        context: ExecutionContext,
    ) -> None:
        self._service.execute(context)