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

        try:
            from cfdlab.su2 import SU2Backend

            self.register(SU2Backend())

        except Exception:
            #
            # Backend unavailable.
            #
            pass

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