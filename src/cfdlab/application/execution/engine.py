# src/cfdlab/application/execution/engine.py

from __future__ import annotations

from abc import ABC, abstractmethod

from .request import ExecutionRequest
from .result import ExecutionResult


class ExecutionEngine(ABC):
    """
    Abstract execution runtime.
    """

    @abstractmethod
    def execute(
        self,
        request: ExecutionRequest,
    ) -> ExecutionResult:
        """
        Execute one request.
        """