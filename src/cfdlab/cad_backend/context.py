# src/cfdlab/cad_backend/context.py

from __future__ import annotations

from contextlib import AbstractContextManager
from typing import Any


class CADContext(AbstractContextManager):
    """
    Generic wrapper around a CAD application's context manager.

    CFDLab does not implement CAD contexts itself.
    It only forwards enter/exit calls to the underlying CAD API.
    """

    def __init__(
        self,
        context: AbstractContextManager,
    ) -> None:
        self._context = context

    def __enter__(self) -> Any:
        return self._context.__enter__()

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ) -> bool | None:
        return self._context.__exit__(
            exc_type,
            exc_value,
            traceback,
        )