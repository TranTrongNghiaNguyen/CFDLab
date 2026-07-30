"""Siemens NXOpen journal template for parametric wing CAD.

Run with NX batch:
    /path/to/NXBIN/run_journal nx_wing_journal.py

CFDLab passes parameters by environment variables:
    CFD_CHORD, CFD_SPAN, CFD_SWEEP_DEG, CFD_TWIST_DEG, CFD_OUT

This file is intentionally a production-style skeleton: the exact NXOpen feature
calls vary by NX version and modeling standard, but the parameter ingestion,
part creation, save/export contract and exit behavior are fixed.
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import NXOpen  # type: ignore


def env_float(name: str, default: float) -> float:
    return float(os.environ.get(name, str(default)))


def main():
    chord = env_float("CFD_CHORD", 1.0)
    span = env_float("CFD_SPAN", 0.3)
    sweep = env_float("CFD_SWEEP_DEG", 15.0)
    twist = env_float("CFD_TWIST_DEG", -2.0)
    out = Path(os.environ.get("CFD_OUT", "wing.step")).resolve()

    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # TODO production implementation:
    # 1. Create root and tip airfoil curves with NXOpen.CurveCollection.
    # 2. Apply sweep offset tan(sweep)*span and tip twist.
    # 3. Loft through sections with Features.ThroughCurvesBuilder.
    # 4. Sew/solidify if required by downstream mesher.
    # 5. Export STEP to `out`.
    #
    # Pseudocode contract:
    # root_section = create_naca_curve(work_part, chord, z=0.0, twist=0.0)
    # tip_section = create_naca_curve(work_part, chord*0.55, z=span, twist=twist, x_offset=tan(sweep)*span)
    # wing_body = loft_sections(work_part, [root_section, tip_section])
    # export_step(work_part, wing_body, out)

    listing = session.ListingWindow
    listing.Open()
    listing.WriteLine(f"CFDLab NX wing journal received chord={chord}, span={span}, sweep={sweep}, twist={twist}, out={out}")
    listing.WriteLine("TODO: fill NXOpen geometry operations for your NX version/modeling standard.")


if __name__ == "__main__":
    main()
