"""build123d duct CAD adapter.

Creates a simple rectangular duct STEP placeholder suitable as an adapter skeleton.
Replace with sweep/path duct geometry for production.
"""
from __future__ import annotations

import argparse
from pathlib import Path

try:
    from build123d import Box, export_step
except Exception as exc:  # pragma: no cover
    raise SystemExit(f"build123d missing: {exc}")

parser = argparse.ArgumentParser()
parser.add_argument("--length", type=float, default=1.0)
parser.add_argument("--width", type=float, default=0.2)
parser.add_argument("--height", type=float, default=0.1)
parser.add_argument("--out", default="duct.step")
args = parser.parse_args()

solid = Box(args.length, args.width, args.height)
out = Path(args.out)
out.parent.mkdir(parents=True, exist_ok=True)
export_step(solid, out)
print(f"[build123d_duct] wrote {out}")
