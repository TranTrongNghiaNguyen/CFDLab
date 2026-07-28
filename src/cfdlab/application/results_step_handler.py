"""Workflow handler for reading CFD results."""

from __future__ import annotations

from cfdlab.application.execution_context import ExecutionContext
from cfdlab.application.results_step_service import ResultsStepService
from cfdlab.application.step_handler import StepHandler


class ResultsStepHandler(StepHandler):

    def __init__(self, service: ResultsStepService) -> None:
        self._service = service

    def execute(self, context: ExecutionContext) -> None:

        self._service.execute(context)