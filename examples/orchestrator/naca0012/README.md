# NACA0012 — Gmsh + SU2, driven end to end

A real case, not a mock: Gmsh meshes the airfoil and SU2 solves the flow. CFDLab
draws nothing, meshes nothing, and solves nothing here. It renders the solver's
input deck from your parameters, launches each program, and re-runs only what a
parameter change actually invalidated.

## Files

| File | Owner | Role |
|------|-------|------|
| `project.toml` | you | parameters, the two backends, the node graph, the AoA study |
| `naca0012.geo` | Gmsh | airfoil + circular farfield; every value is a `DefineConstant` the orchestrator overrides with `-setnumber` |
| `case.cfg.in` | SU2 | config template; `{solve.aoa}` and friends are filled in before launch |
| `case.cfg` | generated | the deck SU2 actually reads |
| `mesh.su2`, `history.csv`, `flow.vtu`, `surface_flow.csv`, `restart.dat` | generated | program output |

Angle of attack and Mach live inside the SU2 deck rather than on its command
line, which is exactly why the template step exists. Mesh sizing goes straight
onto Gmsh's argument vector.

## Requirements

`gmsh` and `SU2_CFD` on PATH. Check with:

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator examples/orchestrator/naca0012/project.toml --doctor
```

## Run it

```bash
cd /home/nghia/Research/CFDLab
export PYTHONPATH=src
python3 -m cfdlab.orchestrator examples/orchestrator/naca0012/project.toml
```

Then at the prompt:

```text
cfdlab> run                    # mesh, then solve
cfdlab> set solve.aoa 4.0      # only the solve re-runs; the mesh is kept
cfdlab> set mesh.size 0.008    # mesh and solve both re-run
cfdlab> history solve          # the exact command, exit code, duration, output digests
```

`set solve.aoa` re-running the solve alone is the whole point of the dependency
graph: the mesh does not depend on angle of attack, so re-meshing would only cost
time.

## Angle-of-attack polar

```bash
python3 -m cfdlab.orchestrator examples/orchestrator/naca0012/project.toml --sweep polar.csv
```

CL and CD are read from the columns of SU2's own `history.csv`, not scraped from
the screen table. Result from the run in this directory (Mach 0.5, Euler, 250
iterations):

| AoA (deg) | CL | CD |
|-----------|----|----|
| 0 | 0.0017 | -0.0049 |
| 2 | 0.2416 | -0.0048 |
| 4 | 0.4876 | 0.0009 |
| 6 | 0.7102 | 0.0082 |

The lift slope is about 0.118 per degree. Thin-airfoil theory with the
Prandtl-Glauert correction gives 2π/√(1-0.5²) ≈ 0.127 per degree, so the coarse
mesh is around 7% low — the right behaviour for this resolution.

Do not read the drag as physical. It is near zero and even slightly negative,
which is correct for an inviscid Euler solve on a coarse mesh: there is no
viscosity to produce friction drag, and subsonic Euler has no wave drag either,
so what remains is discretization error. Refine `mesh.size` and it moves toward
zero. For real drag you need a viscous solver setup (`SOLVER= RANS`), which is a
different case.
