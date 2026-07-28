"""Gmsh mesh provider."""

from __future__ import annotations

import gmsh
import numpy as np

from cfdlab.mesh.factory import MeshFactory
from cfdlab.mesh.provider import MeshProvider
from cfdlab.mesh.mesher import Mesher
from cfdlab.geometry_backend.backend import GeometryBackend
from cfdlab.geometry_backend.gmsh_occ_backend import (
    GmshOCCBackend,
)
from .gmsh_mesher import GmshMesher
from cfdlab.mesh.capability import MeshCapability
from contextlib import contextmanager

class GmshProvider(MeshProvider):
    """Mesh provider using the Gmsh Python API."""

    def __init__(
        self,
        geometry_backend: GeometryBackend | None = None,
        mesher: Mesher | None = None,
    ):
        self._geometry_backend = (
            geometry_backend
            or GmshOCCBackend()
        )

        self._mesher = (
            mesher
            or GmshMesher()
        )

    _CAPABILITIES = frozenset({
        MeshCapability.GENERATE,
    })

    @contextmanager
    def _session(self):
        """Manage a Gmsh session."""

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
        """Create a mesh model."""

        return MeshFactory().create(
            name=name,
            nodes=nodes,
            elements=elements,
        )

    @property
    def name(self) -> str:
        return "gmsh"

    def generate(
        self,
        geometry=None,
        options=None,
    ):
        """
        Legacy API used by existing tests.
        Only verifies that the Gmsh runtime can be initialized.
        """

        with self._session():

            return self._create_mesh(
                name="gmsh_mesh",
                nodes=np.empty((0, 3)),
                elements=np.empty((0, 0), dtype=int),
            )

    def generate_box(
        self,
        length: float,
        width: float,
        height: float,
        mesh_size: float = 0.1,
    ):
        with self._session():

            gmsh.model.add("box")

            gmsh.model.occ.addBox(
                0.0,
                0.0,
                0.0,
                length,
                width,
                height,
            )

            gmsh.model.occ.synchronize()

            gmsh.option.setNumber(
                "Mesh.CharacteristicLengthMin",
                mesh_size,
            )

            gmsh.option.setNumber(
                "Mesh.CharacteristicLengthMax",
                mesh_size,
            )

            gmsh.model.mesh.generate(3)

            _, node_coords, _ = gmsh.model.mesh.getNodes()

            nodes = node_coords.reshape((-1, 3))

            _, _, element_nodes = gmsh.model.mesh.getElements()

            if element_nodes:
                elements = element_nodes[0].reshape((-1, 4))
            else:
                elements = np.empty((0, 4), dtype=int)

            return self._create_mesh(
                name="box",
                nodes=nodes,
                elements=elements,
            )

    def generate_from_geometry(
        self,
        geometry,
        options=None,
    ):
        with self._session():

            gmsh.model.add("geometry")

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