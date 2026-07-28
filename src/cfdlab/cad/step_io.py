from pathlib import Path

from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader

from .io import GeometryIO


class STEPIO(GeometryIO):
    """STEP geometry file I/O."""

    def read(self, filename):
        # Validate input
        if filename is None:
            raise ValueError("Filename cannot be None")

        reader = STEPControl_Reader()

        status = reader.ReadFile(str(Path(filename)))

        if status != IFSelect_RetDone:
            raise ValueError(f"Failed to read STEP file: {filename}")

        reader.TransferRoots()

        return reader.OneShape()