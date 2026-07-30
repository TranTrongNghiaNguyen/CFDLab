"""
Backend registry.
"""

from __future__ import annotations

from .backend import Backend


class BackendRegistry:
    """
    Registry of available solver backends.
    """

    def __init__(self):

        self._backends: dict[str, Backend] = {}

        self._register_defaults()

    def _register_defaults(self):
        """
        Register the backends that ship with CFDLab.

        Only an import failure is tolerated, and only because an optional
        backend may legitimately be absent from the installation. Anything the
        constructor itself raises is a defect and propagates: the bare
        ``except Exception: pass`` this replaces turned a broken backend into an
        empty registry with no message, so the first symptom was an unrelated
        ``KeyError`` from ``get()`` far away from the cause.
        """

        try:
            from cfdlab.su2 import SU2Backend

        except ImportError:
            return

        self.register(SU2Backend())

    def register(
        self,
        backend: Backend,
    ):

        self._backends[backend.name] = backend

    def get(
        self,
        name: str,
    ) -> Backend:

        return self._backends[name]

    def names(self):

        return sorted(self._backends)

    def clear(self):

        self._backends.clear()