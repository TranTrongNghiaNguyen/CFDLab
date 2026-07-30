# src/cfdlab/cad_backend/registry.py

from __future__ import annotations

from .backend import CADBackend


class CADBackendRegistry:
    """
    Registry of CAD backends.
    """

    _registry: dict[str, CADBackend] = {}

    @classmethod
    def register(
        cls,
        backend: CADBackend,
    ) -> None:

        key = backend.name.lower()

        existing = cls._registry.get(key)

        if existing is not None:

            #
            # Replace an existing backend of the same type.
            #
            if type(existing) is type(backend):
                cls._registry[key] = backend
                return

            raise ValueError(
                f"CAD backend {backend.name!r} "
                "is already registered."
            )

        cls._registry[key] = backend

    @classmethod
    def get(
        cls,
        name: str,
    ) -> CADBackend:

        key = name.lower()

        try:
            return cls._registry[key]

        except KeyError as exc:
            raise ValueError(
                f"Unknown CAD backend: {name!r}"
            ) from exc

    @classmethod
    def create_session(
        cls,
        name: str,
    ):

        return cls.get(
            name,
        ).create_session()

    @classmethod
    def names(
        cls,
    ) -> tuple[str, ...]:

        return tuple(
            sorted(
                cls._registry,
            )
        )