"""FreeCAD batch CAD adapter for a parametric wing.

Run with:
    FreeCADCmd freecad_wing.py --chord 1.0 --span 0.3 --out wing.step

This is a reference journal. Replace placeholder construction with detailed
Part/BRep operations for your production model.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import FreeCAD as App  # type: ignore
import Part  # type: ignore


def make_airfoil_wire(chord: float, z: float, sweep_deg: float, twist_deg: float, scale: float):
    pts = []
    for i in range(41):
        x = chord * scale * i / 40
        xc = x / (chord * scale)
        yt = 5 * 0.12 * chord * scale * (0.2969 * math.sqrt(max(xc, 0)) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4)
        pts.append((x, yt))
    for i in range(39, 0, -1):
        x = chord * scale * i / 40
        xc = x / (chord * scale)
        yt = 5 * 0.12 * chord * scale * (0.2969 * math.sqrt(max(xc, 0)) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4)
        pts.append((x, -yt))
    twist = math.radians(twist_deg)
    xoff = math.tan(math.radians(sweep_deg)) * z
    vectors = []
    for x, y in pts:
        xr = x * math.cos(twist) - y * math.sin(twist) + xoff
        yr = x * math.sin(twist) + y * math.cos(twist)
        vectors.append(App.Vector(xr, yr, z))
    vectors.append(vectors[0])
    return Part.makePolygon(vectors)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chord", type=float, default=1.0)
    parser.add_argument("--span", type=float, default=0.3)
    parser.add_argument("--sweep-deg", type=float, default=15.0)
    parser.add_argument("--twist-deg", type=float, default=-2.0)
    parser.add_argument("--tip-scale", type=float, default=0.55)
    parser.add_argument("--out", default="wing.step")
    args = parser.parse_args()

    root = make_airfoil_wire(args.chord, 0.0, args.sweep_deg, 0.0, 1.0)
    tip = make_airfoil_wire(args.chord, args.span, args.sweep_deg, args.twist_deg, args.tip_scale)
    shell = Part.makeLoft([root, tip], True, False)

    doc = App.newDocument("wing")
    obj = doc.addObject("Part::Feature", "Wing")
    obj.Shape = shell
    doc.recompute()
    Part.export([obj], str(Path(args.out).resolve()))
    print(f"[freecad_wing] wrote {args.out}")


main()
