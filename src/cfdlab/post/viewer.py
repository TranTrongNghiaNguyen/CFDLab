"""
3D viewer based on PyVista.
"""

from __future__ import annotations

from pathlib import Path

import pyvista as pv


class Viewer:
    """
    View CFD results.
    """

    def read(self, filename: str | Path):
        """
        Read a VTK/VTU file.
        """

        filename = Path(filename)

        if not filename.exists():
            raise FileNotFoundError(filename)

        return pv.read(filename)

    def info(self, filename: str | Path):
        """
        Print mesh information.
        """

        mesh = self.read(filename)

        print(mesh)

    def available_scalars(self, filename: str | Path):
        """
        Return available scalar fields.
        """

        mesh = self.read(filename)

        return list(mesh.array_names)

    def open(
        self,
        filename: str | Path,
        scalars: str | None = None,
    ):
        """
        Open a VTK/VTU file.
        """

        mesh = self.read(filename)

        mesh.plot(
            scalars=scalars,
        )

    def screenshot(
        self,
        filename: str | Path,
        output: str = "figure.png",
    ):
        """
        Save a screenshot.
        """

        mesh = self.read(filename)

        plotter = pv.Plotter(off_screen=True)

        plotter.add_mesh(mesh)

        plotter.show(auto_close=False)

        plotter.screenshot(output)

        plotter.close()

        print(f"Screenshot saved to: {output}")
