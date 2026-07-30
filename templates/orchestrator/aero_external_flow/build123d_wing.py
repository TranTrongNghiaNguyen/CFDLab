"""build123d wing CAD adapter.

Run directly:
    python3 build123d_wing.py --chord 1.0 --span 0.3 --sweep-deg 15 --twist-deg -2 --out wing.step

Run via CFDLab backend:
    command = ["python3", "build123d_wing.py", "--chord", "{geometry.chord}", ...]

This script creates a simple tapered/swept wing-like solid and exports STEP.
It is intentionally conservative so it works as a reference adapter. For research
geometry, replace the rectangular profiles with real airfoil sections.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

try:
    from build123d import BuildPart, Location, Plane, Polyline, make_face, loft, export_step
except Exception as exc:  # pragma: no cover - depends on local install
    raise SystemExit(
        "build123d is not importable. Install with: python3 -m pip install build123d\n"
        f"Original error: {exc}"
    )


def naca_00xx_points(chord: float, thickness: float = 0.12, n: int = 40):
    pts_upper = []
    pts_lower = []
    for i in range(n + 1):
        x = chord * i / n
        xc = x / chord
        yt = 5 * thickness * chord * (
            0.2969 * math.sqrt(max(xc, 0.0))
            - 0.1260 * xc
            - 0.3516 * xc**2
            + 0.2843 * xc**3
            - 0.1015 * xc**4
        )
        pts_upper.append((x, yt))
        pts_lower.append((x, -yt))
    return pts_upper + list(reversed(pts_lower[1:-1]))


def airfoil_wire(chord: float, thickness: float, z: float, sweep: float, twist_deg: float, scale: float):
    pts = []
    twist = math.radians(twist_deg)
    x_offset = math.tan(math.radians(sweep)) * z
    for x, y in naca_00xx_points(chord * scale, thickness):
        xr = x * math.cos(twist) - y * math.sin(twist) + x_offset
        yr = x * math.sin(twist) + y * math.cos(twist)
        pts.append((xr, yr, z))
    pts.append(pts[0])
    return Polyline(*pts)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chord", type=float, default=float(__import__("os").environ.get("CFD_CHORD", 1.0)))
    parser.add_argument("--span", type=float, default=float(__import__("os").environ.get("CFD_SPAN", 0.3)))
    parser.add_argument("--sweep-deg", type=float, default=float(__import__("os").environ.get("CFD_SWEEP_DEG", 15.0)))
    parser.add_argument("--twist-deg", type=float, default=float(__import__("os").environ.get("CFD_TWIST_DEG", -2.0)))
    parser.add_argument("--tip-scale", type=float, default=float(__import__("os").environ.get("CFD_TIP_SCALE", 0.55)))
    parser.add_argument("--thickness", type=float, default=float(__import__("os").environ.get("CFD_THICKNESS", 0.12)))
    parser.add_argument("--out", default=__import__("os").environ.get("CFD_OUT", "wing.step"))
    args = parser.parse_args()

    root = airfoil_wire(args.chord, args.thickness, 0.0, args.sweep_deg, 0.0, 1.0)
    tip = airfoil_wire(args.chord, args.thickness, args.span, args.sweep_deg, args.twist_deg, args.tip_scale)

    with BuildPart() as part:
        loft([root, tip])

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    export_step(part.part, out)
    print(f"[build123d_wing] wrote {out}")


if __name__ == "__main__":
    main()
