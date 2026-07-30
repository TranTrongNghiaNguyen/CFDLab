"""ParaView pvpython contour adapter for external aero results.

Run:
    pvpython paraview_contour.py --input flow.vtu --output contour.png --field Mach
"""
from __future__ import annotations

import argparse

from paraview.simple import *  # type: ignore

parser = argparse.ArgumentParser()
parser.add_argument("--input", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--field", default="Mach")
args = parser.parse_args()

reader = OpenDataFile(args.input)
view = CreateView("RenderView")
view.ViewSize = [1600, 900]
display = Show(reader, view)
display.Representation = "Surface"
ColorBy(display, ("POINTS", args.field))
display.RescaleTransferFunctionToDataRange(True, False)
view.ResetCamera()
Render(view)
SaveScreenshot(args.output, view)
print(f"[paraview_contour] wrote {args.output}")
