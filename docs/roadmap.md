# SUB CFDLab Roadmap

## Vision

CFDLab is a Python-based CFD framework designed with Clean Architecture,
Test-Driven Development (TDD), and modular engineering principles.

The objective is to build an extensible CFD platform capable of handling:

- CAD geometry
- Mesh generation
- Field management
- Boundary conditions
- Physical models
- Numerical solvers
- Post-processing
- Visualization

---

# Phase 1 — Core Domain

## CAD

- [x] GeometryModel
- [x] GeometryFactory
- [x] GeometryRepository
- [x] GeometryManager
- [x] GeometryCache
- [x] GeometryIO
- [x] STEPProvider
- [ ] IGESProvider
- [ ] STLProvider

---

## Mesh

- [x] MeshModel
- [x] MeshFactory
- [x] MeshRepository
- [x] MeshManager
- [x] MeshIO
- [ ] MeshProvider

---

## Field

- [ ] FieldModel
- [ ] FieldFactory
- [ ] FieldRepository
- [ ] FieldManager
- [ ] FieldIO
- [ ] FieldProvider

---

## Boundary

- [ ] BoundaryModel
- [ ] BoundaryFactory
- [ ] BoundaryRepository
- [ ] BoundaryManager
- [ ] BoundaryIO

---

## Material

- [ ] MaterialModel
- [ ] MaterialFactory
- [ ] MaterialRepository
- [ ] MaterialManager

---

# Phase 2 — Physics

- [ ] Physics
- [ ] Turbulence
- [ ] Transport Models
- [ ] Thermodynamics

---

# Phase 3 — Solver

- [ ] Solver Core
- [ ] Linear Solvers
- [ ] Time Integration
- [ ] OpenFOAM Adapter
- [ ] SU2 Adapter

---

# Phase 4 — Post Processing

- [ ] Results
- [ ] Sampling
- [ ] Visualization
- [ ] Reports

---

# Phase 5 — User Experience

- [ ] CLI
- [ ] GUI
- [ ] Plugin System
- [ ] Documentation