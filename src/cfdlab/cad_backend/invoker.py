# src/cfdlab/cad_backend/invoker.py

from __future__ import annotations

from typing import Any

from .command import CADCommand, ResultRef


class ReflectionInvoker:
    """
    Execute CADCommand objects using Python reflection.

    The invoker knows nothing about NX, Build123d, FreeCAD,
    or any CAD concepts. It only resolves objects and invokes
    Python callables.
    """

    def __init__(self) -> None:
        self._results: list[Any] = []

    @property
    def results(self) -> tuple[Any, ...]:
        """
        Read-only view of invocation results.
        """
        return tuple(self._results)

    def clear(self) -> None:
        """
        Remove all cached results.
        """
        self._results.clear()

    def resolve(
        self,
        root: Any,
        path: str,
    ) -> Any:
        """
        Resolve a dotted attribute path starting at ``root``.
        """

        current = root

        if not path:
            return current

        for name in path.split("."):
            current = getattr(current, name)

        return current

    def invoke(
        self,
        root: Any,
        path: str,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        """
        Resolve ``path`` and call it with the given arguments.
        """

        target = self.resolve(root, path)

        if not callable(target):
            raise TypeError(
                f"'{path}' is not callable."
            )

        return target(*args, **kwargs)

    def execute(
        self,
        root: Any,
        command: CADCommand,
    ) -> Any:
        """
        Execute one CADCommand and cache its result.
        """

        parent = self._resolve_parent(root, command.parent)

        result = self.invoke(
            parent,
            command.target,
            *self._resolve_args(command.args),
            **self._resolve_kwargs(command.kwargs),
        )

        self._results.append(result)

        return result

    # ---------------------------------------------------------
    # Internal helpers
    # ---------------------------------------------------------

    def _resolve_parent(
        self,
        root: Any,
        parent: ResultRef | None,
    ) -> Any:

        if parent is None:
            return root

        return self._resolve_ref(parent)

    def _resolve_args(
        self,
        args: tuple[Any, ...],
    ) -> tuple[Any, ...]:

        return tuple(
            self._resolve_value(arg)
            for arg in args
        )

    def _resolve_kwargs(
        self,
        kwargs: dict[str, Any],
    ) -> dict[str, Any]:

        return {
            key: self._resolve_value(value)
            for key, value in kwargs.items()
        }

    def _resolve_value(
        self,
        value: Any,
    ) -> Any:

        if isinstance(value, ResultRef):
            return self._resolve_ref(value)

        return value

    def _resolve_ref(
        self,
        ref: ResultRef,
    ) -> Any:

        try:
            return self._results[ref.index]

        except IndexError as exc:
            raise IndexError(
                f"Invalid ResultRef({ref.index})"
            ) from exc
