# CFDLab Project Principles

> Guiding principles for the design and development of CFDLab.

Version: 1.0

---

# Philosophy

CFDLab is designed as a modular Computational Fluid Dynamics platform.

Every module should be:

- Independent
- Testable
- Extensible
- Well documented
- Mathematically correct

The long-term goal is to provide a complete CFD workflow from geometry creation to optimization.

---

# Core Principles

## 1. Test Before Feature

Every new feature starts with tests.

Development follows the TDD workflow.

```
Tests

↓

Implementation

↓

Refactor

↓

Commit
```

---

## 2. Stable Modules Are Frozen

Completed phases are considered stable.

Stable modules should not be modified unless:

- fixing bugs
- improving documentation
- improving performance without changing APIs

---

## 3. Mathematical Correctness First

Correct numerical and geometric behavior always has higher priority than performance.

Never sacrifice correctness for convenience.

---

## 4. Clean Architecture

Separate responsibilities.

Typical layers:

```
Facade

↓

Repository

↓

Database

↓

Record
```

Providers are independent from datasets.

---

## 5. External Libraries Stay Behind Adapters

External software should never leak into the public API.

Examples:

- OpenCASCADE
- Gmsh
- OpenFOAM
- SU2

Users should interact only with CFDLab interfaces.

---

## 6. Small Public APIs

Keep public APIs simple.

Hide implementation details.

Avoid exposing internal classes.

---

## 7. Prefer Composition

Prefer composition over inheritance whenever practical.

Inheritance is reserved for well-defined abstractions such as providers or adapters.

---

## 8. Avoid Code Duplication

Shared behavior belongs in common base classes or utility modules.

Every duplicated block should eventually have one implementation.

---

## 9. Documentation Is Part of the Code

Every major architectural decision should be documented.

Project documentation evolves together with the source code.

---

## 10. One Milestone, One Commit

Commits should represent complete and working milestones.

Never commit failing tests.

---

## 11. Backward Compatibility

Public APIs should remain stable whenever possible.

Breaking changes require documentation and migration notes.

---

## 12. Domain-Driven Naming

Names should reflect engineering concepts.

Examples:

- Airfoil
- AirfoilRecord
- AirfoilRepository
- AirfoilDataset
- DatasetProvider
- CADKernel
- MeshKernel

Avoid ambiguous names.

---

## 13. Performance Comes After Correctness

Optimize only after correctness has been verified.

Profile before optimizing.

---

## 14. Continuous Refactoring

Refactoring is encouraged when protected by tests.

The goal is cleaner architecture without changing behavior.

---

## 15. Long-Term Vision

CFDLab aims to become an integrated aerospace engineering platform covering:

- Geometry
- Airfoil Library
- CAD
- Mesh Generation
- CFD Solvers
- Post Processing
- Optimization
- Aeroelasticity
- Reduced Order Models
- Graphical User Interface

Every contribution should move the project closer to this vision.

## 16. Incremental Development

Large features are developed through small, testable milestones.

Typical workflow:

Sprint 1

↓

10 tests

↓

Sprint 2

↓

20 tests

↓

Sprint 3

↓

30 tests

↓

Sprint 4

↓

40 tests     (có thể tùy chỉnh số lượng test và chất lượng test)

↓

Refactor

↓

Git Commit

This workflow minimizes regression and keeps the project continuously stable.

## 17. One-Way Dependencies

Higher-level modules orchestrate lower-level modules.

Dependencies always point downward.

Example:

AirfoilDataset
      │
      ▼
MultiProvider
      │
 ┌────┴────┐
 ▼         ▼
Cache   Download
      │
      ▼
DatasetProvider

Rules:

- Modules at the same layer must not depend on each other.
- DownloadManager never calls CacheManager.
- CacheManager never calls DownloadManager.
- Providers know nothing about downloading or caching.
- MultiProvider is responsible for orchestration.