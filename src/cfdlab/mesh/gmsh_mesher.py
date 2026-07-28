"""Gmsh mesh extraction."""

from __future__ import annotations

import gmsh
import numpy as np

from cfdlab.mesh.factory import MeshFactory
from .mesher import Mesher

class GmshMesher(Mesher):
    """Extract mesh data from the current Gmsh model."""

    def generate(
        self,
        dimension: int,
        options: dict | None = None,
    ):
        options = options or {}

        mesh_size = options.get("mesh_size")

        if mesh_size is not None:

            gmsh.option.setNumber(
                "Mesh.CharacteristicLengthMin",
                mesh_size,
            )

            gmsh.option.setNumber(
                "Mesh.CharacteristicLengthMax",
                mesh_size,
            )

# Use a robust default 3D meshing algorithm.
#
# Some Gmsh versions may fail to mesh sharp cones with the
# built-in default algorithm. CFDLab therefore defaults to
# algorithm 4 for consistent behavior.
#
# Users can override this by passing:
#
#     options={"algorithm3d": <value>}
#
# to MeshGenerator.generate().
        algorithm3d = options.get("algorithm3d", 4)

        gmsh.option.setNumber(
            "Mesh.Algorithm3D",
            algorithm3d,
        )

        gmsh.model.mesh.generate(
            dimension,
        )

        order = options.get("order")

        if order is not None:
            gmsh.model.mesh.setOrder(order)

        return self.extract_mesh(
            dimension,
        )

    def extract_mesh(
        self,
        dimension: int,
    ):

        # -----------------------------
        # Nodes
        # -----------------------------

        _, node_coords, _ = gmsh.model.mesh.getNodes()

        nodes = node_coords.reshape((-1, 3))

        # -----------------------------
        # Elements
        # -----------------------------

        element_types, _, element_nodes = (
            gmsh.model.mesh.getElements()
        )

        elements = np.empty((0, 0), dtype=int)

        for etype, connectivity in zip(
            element_types,
            element_nodes,
        ):

            (
                _,
                dim,
                _,
                nnode,
                _,
                _,
            ) = gmsh.model.mesh.getElementProperties(
                etype
            )

            if dim != dimension:
                continue

            elements = np.asarray(
                connectivity,
                dtype=int,
            ).reshape((-1, nnode))

            break

        return MeshFactory().create(
            name="gmsh_mesh",
            nodes=nodes,
            elements=elements,
        )
