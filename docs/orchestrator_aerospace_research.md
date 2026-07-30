# Aerospace Research Orchestrator v2

This layer is for complex aerodynamic research workflows while preserving the CFDLab rule: CFDLab does **not** create CAD geometry, generate mesh, solve equations, or post-process fields by itself. It prepares case workspaces, renders input decks, calls external tools, records logs/provenance, and extracts scalar metrics from outputs produced by those tools.

## New production concepts

- `CaseWorkspace`: creates `runs/<run_id>/<case_id>/inputs`, `artifacts`, `logs`, `results`, and `state`.
- `RunContext`: exposes safe template variables such as `{case.root}`, `{case.inputs}`, `{artifacts.mesh}`, `{logs.solver}`.
- `InputDeck`: renders solver/mesher/CAD input files from templates before delegating to the backend.
- `BackendProfile`: declares capabilities for open-source and commercial tools, including license/MPI hints.
- `AerodynamicSweep`: builds AoA/Mach/Reynolds case matrices for polar studies.
- `polar_metrics`: standard CL/CD/CM/residual extractors for solver/post logs.

## Typical aircraft/aero pipeline

```text
parameters/study
  -> render FreeCAD/NX script
  -> call CAD backend
  -> validate STEP/IGES artifact
  -> render gmsh/Pointwise/Fluent Meshing script
  -> call mesher backend
  -> validate mesh artifact
  -> render SU2/OpenFOAM/Fluent solver input
  -> call solver backend locally/HPC
  -> extract CL/CD/CM/residual
  -> convergence/optimization/reporting
```

All heavy engineering work is done by the selected backend programs.

## Backend profile examples

Open-source:

```toml
[backends.su2]
command = ["mpirun", "-np", "{resources.ranks}", "SU2_CFD", "{case.inputs}/case.cfg"]
```

Commercial:

```toml
[backends.fluent]
command = ["fluent", "3ddp", "-g", "-t", "{resources.ranks}", "-i", "{case.inputs}/fluent.jou"]
```

The orchestrator only launches the commercial program in the way licensed users configure it; it does not bypass or emulate vendor software.
