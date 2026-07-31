# ADR-003: Stdlib-only orchestrator core

**Status:** Accepted  
**Date:** 2026-07  
**Deciders:** TranTrongNghiaNguyen

---

## Context

CFDLab's primary product is the orchestrator. It must be usable on HPC clusters
and in restricted CI environments where installing compiled Python packages is
difficult or prohibited.

The scientific stack (numpy, scipy, gmsh, meshio, build123d, matplotlib, pyvista)
is large, has compiled C/C++/Fortran extensions, and frequently breaks on non-standard
glibc versions or on nodes without GPU libraries.

The question was: should the orchestrator depend on any of these packages?

---

## Decision

The orchestrator core (`src/cfdlab/orchestrator/`) uses **only the Python standard library**.
No third-party imports are allowed in the orchestrator subpackage.

The scientific stack is moved to optional **extras**:
- `cfdlab[numerical]` — numpy, scipy, pandas
- `cfdlab[geometry]` — gmsh, meshio, build123d
- `cfdlab[visualization]` — matplotlib, pyvista
- `cfdlab[all]` — all of the above

`pip install cfdlab` installs zero compiled wheels.

---

## Rationale

The orchestrator's job is to launch processes. The only things it needs to do that are:
- Parse TOML files (standard library `tomllib` since Python 3.11)
- Hash files (standard library `hashlib`)
- Launch subprocesses (standard library `subprocess`)
- Read and write JSON state files (standard library `json`)
- Poll file modification times (standard library `os.stat`)

All of these are in the standard library.

Keeping the orchestrator stdlib-only means:
- `pip install cfdlab` works on any Python 3.12+ installation with no C compiler.
- It installs in seconds, not minutes.
- It works on an HPC login node without root access.
- The CI job `orchestrator-install` verifies that a fresh install of `cfdlab`
  (no extras) produces a working `cfdlab-orchestrator` binary.

---

## Consequences

**Positive:**
- Minimal installation: one package, no compiled dependencies.
- Works anywhere Python 3.12 runs.
- The `orchestrator-install` CI job provides a regression test.

**Negative:**
- Modules outside `orchestrator/` that need numpy or gmsh must be in the extras path.
- Contributors must not add third-party imports to the orchestrator package.
  Ruff and mypy catch most violations; code review catches the rest.

**Neutral:**
- The research subpackages (airfoil, cad, mesh, geometry) are unaffected.
  They continue to use the scientific stack via the extras.

---

## Enforcement

The CI `orchestrator-install` job installs `cfdlab` without any extras and
verifies `cfdlab-orchestrator --help` works. If a third-party import is
accidentally added to the orchestrator, this job will fail immediately.
