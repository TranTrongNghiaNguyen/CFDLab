"""Mesh domain model."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass(slots=True)
class MeshModel:
    """Backend-independent mesh representation."""

    name: str

    nodes: np.ndarray = field(
        default_factory=lambda: np.empty((0, 3))
    )

    elements: np.ndarray = field(
        default_factory=lambda: np.empty((0, 0), dtype=int)
    )

    metadata: dict = field(default_factory=dict)

    @property
    def n_nodes(self) -> int:
        """Return the number of mesh nodes."""
        return int(self.nodes.shape[0])

    @property
    def n_elements(self) -> int:
        """Return the number of mesh elements."""
        return int(self.elements.shape[0])

    @property
    def dimension(self) -> int:
        """
        Return the mesh dimension.

        Returns
        -------
        0
            Empty mesh.
        2
            Planar mesh.
        3
            Three-dimensional mesh.
        """
        if self.n_nodes == 0:
            return 0

        z = self.nodes[:, 2]

        return 2 if np.allclose(z, z[0]) else 3

    @property
    def nodes_per_element(self) -> int:
        """Return the number of nodes per element."""
        if self.n_elements == 0:
            return 0

        return int(self.elements.shape[1])

    @property
    def cell_type(self) -> str:
        """Return a generic element type."""

        lookup = {
            (2, 3): "triangle",
            (2, 4): "quadrilateral",
            (3, 4): "tetrahedron",
            (3, 8): "hexahedron",
        }

        return lookup.get(
            (
                self.dimension,
                self.nodes_per_element,
            ),
            "unknown",
        )

    @property
    def bounding_box(
        self,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Return the mesh bounding box as (min, max).
        """
        if self.n_nodes == 0:
            origin = np.zeros(3)
            return origin, origin

        return (
            self.nodes.min(axis=0),
            self.nodes.max(axis=0),
        )