# src/cfdlab/cad_backend/session.py

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from .command import CADCommand
from .context import CADContext
from .invoker import ReflectionInvoker


class CADSession(ABC):
    """
    Abstract session with a CAD application.

    A session only forwards calls to the CAD API through
    reflection; it never reimplements CAD functionality.
    """

    def __init__(self) -> None:

        self._invoker = ReflectionInvoker()

    @property
    @abstractmethod
    def root(self) -> Any:
        ...

    @abstractmethod
    def connect(self) -> None:
        ...

    @abstractmethod
    def disconnect(self) -> None:
        ...

    def resolve(
        self,
        path: str,
    ) -> Any:
        """
        Resolve a dotted attribute path on the session root.
        """

        return self._invoker.resolve(
            self.root,
            path,
        )

    def invoke(
        self,
        path: str,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        """
        Call a CAD API member directly.
        """

        return self._invoker.invoke(
            self.root,
            path,
            *args,
            **kwargs,
        )

    def context(
        self,
        path: str,
        *args: Any,
        **kwargs: Any,
    ) -> CADContext:
        """
        Wrap a CAD context manager, e.g. Build123d's BuildPart.
        """

        return CADContext(
            self.invoke(
                path,
                *args,
                **kwargs,
            )
        )

    def execute(
        self,
        command: CADCommand,
    ) -> Any:
        """
        Execute a single CADCommand.
        """

        return self._invoker.execute(
            self.root,
            command,
        )
