# CFDLab Context

> Domain glossary for the CFDLab project.

---

# Core Philosophy

CFDLab is a modular CFD platform.

Each phase is developed independently.

Stable phases should not be modified unless fixing bugs.

---

# Core Concepts

## Geometry Kernel

Provides pure 2D geometry operations.

Examples:

- Airfoil
- Interpolation
- Validation
- Repair
- IO

This module has no dependency on CAD or CFD.

---

## AirfoilRecord

Metadata describing one airfoil.

Contains

- name
- filename
- metadata

Can load a Geometry Airfoil.

---

## AirfoilDatabase

Stores AirfoilRecord objects.

Does not access files.

---

## AirfoilRepository

Loads records from filesystem.

Owns AirfoilDatabase.

---

## AirfoilDataset

High-level user API.

Acts as the facade of the Airfoil Library.

---

## DatasetProvider

Abstract provider of airfoil datasets.

Examples

- UIUCProvider
- LocalFolderProvider
- G2AeroProvider
- NASAProvider

---

## CAD Kernel

Responsible for

- Curves
- Surfaces
- Solids

Consumes Geometry Kernel.

Never modifies Geometry Kernel.

---

## Mesh Kernel

Consumes CAD geometry.

Produces computational mesh.

---

## CFD Core

Runs external solvers.

Examples

- OpenFOAM
- SU2
- Nektar++
