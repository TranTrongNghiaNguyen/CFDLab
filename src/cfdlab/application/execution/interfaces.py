# src/cfdlab/application/execution/interfaces.py

from __future__ import annotations

from abc import ABC, abstractmethod

from .request import ExecutionRequest
from .result import ExecutionResult


class ExecutionEngine(ABC):
    """
    Base execution engine.

    An execution engine owns the execution lifecycle while
    subclasses implement the actual execution mechanism.
    """

    def run(
        self,
        request: ExecutionRequest,
    ) -> ExecutionResult:
        """
        Execute a request through the complete lifecycle.
        """

        self.validate(request)

        self.prepare(request)

        try:
            result = self.execute(request)
        finally:
            self.cleanup(request)

        return result

    def validate(
        self,
        request: ExecutionRequest,
    ) -> None:
        """
        Validate request before execution.
        """
        request.task.validate()

    def prepare(
        self,
        request: ExecutionRequest,
    ) -> None:
        """
        Allocate runtime resources.
        """

    @abstractmethod
    def execute(
        self,
        request: ExecutionRequest,
    ) -> ExecutionResult:
        """
        Execute request.
        """

    def cleanup(
        self,
        request: ExecutionRequest,
    ) -> None:
        """
        Release runtime resources.
        """