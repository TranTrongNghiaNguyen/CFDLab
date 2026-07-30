"""Gmsh mesh provider."""

from __future__ import annotations

from contextlib import contextmanager

import gmsh
import numpy as np

from cfdlab.geometry.primitives import Box
from cfdlab.geometry_backend.backend import GeometryBackend
from cfdlab.geometry_backend.gmsh_occ_backend import GmshOCCBackend
from cfdlab.mesh.capability import MeshCapability
from cfdlab.mesh.factory import MeshFactory
from cfdlab.mesh.mesher import Mesher
from cfdlab.mesh.provider import MeshProvider

from .gmsh_mesher import GmshMesher


class GmshProvider(MeshProvider):
    """Mesh provider using the Gmsh Python API."""

    _CAPABILITIES = frozenset(
        {
            MeshCapability.GENERATE,
        }
    )

    def __init__(
        self,
        geometry_backend: GeometryBackend | None = None,
        mesher: Mesher | None = None,
        mesh_factory: MeshFactory | None = None,
    ) -> None:

        self._geometry_backend = (
            geometry_backend
            if geometry_backend is not None
            else GmshOCCBackend()
        )

        self._mesher = (
            mesher
            if mesher is not None
            else GmshMesher()
        )

        self._mesh_factory = (
            mesh_factory
            if mesh_factory is not None
            else MeshFactory()
        )

    @property
    def name(self) -> str:
        return "gmsh"

    @contextmanager
    def _session(self):

        gmsh.initialize()

        try:
            yield
        finally:
            gmsh.finalize()

    def _create_mesh(
        self,
        name: str,
        nodes,
        elements,
    ):

        return self._mesh_factory.create(
            name=name,
            nodes=nodes,
            elements=elements,
        )

    def generate(
        self,
        geometry=None,
        options=None,
    ):

        if geometry is None:

            with self._session():

                return self._create_mesh(
                    name="gmsh_mesh",
                    nodes=np.empty((0, 3)),
                    elements=np.empty((0, 0), dtype=int),
                )

        return self.generate_from_geometry(
            geometry=geometry,
            options=options,
        )

    def generate_box(
        self,
        length: float,
        width: float,
        height: float,
        mesh_size: float = 0.1,
    ):

        geometry = Box(
            name="box",
            length=length,
            width=width,
            height=height,
        )

        mesh = self.generate_from_geometry(
            geometry=geometry,
            options={
                "mesh_size": mesh_size,
            },
        )

        mesh.name = "box"

        return mesh

    def generate_from_geometry(
        self,
        geometry,
        options=None,
    ):

        with self._session():

            gmsh.model.add(geometry.name)

            self._geometry_backend.translate(
                geometry,
            )

            dimension = getattr(
                geometry,
                "dimension",
                2,
            )

            return self._mesher.generate(
                dimension=dimension,
                options=options,
            )

    def available(self) -> bool:

        try:
            gmsh.initialize()
            return True

        except Exception:
            return False

        finally:
            try:
                gmsh.finalize()
            except Exception:
                pass