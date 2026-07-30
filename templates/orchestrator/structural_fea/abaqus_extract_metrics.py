"""Abaqus post adapter skeleton.

Run with:
    abaqus python abaqus_extract_metrics.py --odb job.odb --out metrics.json
"""
from __future__ import annotations

import argparse
import json

parser = argparse.ArgumentParser()
parser.add_argument("--odb", required=True)
parser.add_argument("--out", default="metrics.json")
args = parser.parse_args()

# In Abaqus Python:
# from odbAccess import openOdb
# odb = openOdb(args.odb)
# step = odb.steps[list(odb.steps.keys())[-1]]
# frame = step.frames[-1]
# max_u = max(v.magnitude for v in frame.fieldOutputs['U'].values)
# max_s = max(v.mises for v in frame.fieldOutputs['S'].values)
# odb.close()
max_u = None
max_s = None

with open(args.out, "w") as f:
    json.dump({"max_displacement": max_u, "max_von_mises": max_s}, f, indent=2)
print(f"[abaqus_extract_metrics] wrote {args.out}")
