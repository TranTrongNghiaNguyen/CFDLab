from __future__ import annotations

from .interfaces import ExecutionEngine
from .request import ExecutionRequest
from .result import ExecutionResult


class ExecutionFacade:
    """
    High-level façade over the execution runtime.

    The façade hides the underlying execution engine from
    application services and workflows.
    """

    def __init__(
        self,
        engine: ExecutionEngine,
    ) -> None:
        self._engine = engine

    def execute(
        self,
        request: ExecutionRequest,
    ) -> ExecutionResult:
        return self._engine.run(request)