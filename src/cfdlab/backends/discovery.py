from __future__ import annotations

from collections.abc import Iterable

from .backend import Backend


def discover_backends() -> Iterable[Backend]:
    """
    Discover available backend implementations.

    Initially this is explicit.
    Future commits will replace it with entry_points().
    """

    backends: list[Backend] = []

    try:
        from cfdlab.su2 import SU2Backend

        backends.append(SU2Backend())
    except Exception:
        pass

    return backends