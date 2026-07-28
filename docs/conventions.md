# CFDLab Development Conventions

Version: 1.0

---

# Purpose

This document defines the development conventions for CFDLab.

Every module, test, and implementation should follow these rules.

The objective is to keep the project:

- Consistent
- Modular
- Testable
- Maintainable
- Extensible

---

# Core Principles

CFDLab is built on:

- Clean Architecture
- SOLID Principles
- Test-Driven Development (TDD)
- Separation of Concerns
- Single Responsibility Principle

Every design decision should support these principles.

---

# Standard Module Structure

Every module must follow the same structure.

```
module/

    __init__.py

    model.py
    factory.py
    repository.py
    manager.py
    io.py
    provider.py

    models/
```

Example:

```
mesh/

    model.py
    factory.py
    repository.py
    manager.py
    io.py
    provider.py

    models/
```

---

# File Responsibilities

## model.py

Contains the primary domain entity.

Example:

- GeometryModel
- MeshModel
- FieldModel

Only one primary model should exist.

---

## models/

Contains secondary domain objects.

Examples:

- MassProperties
- BoundingBox
- MeshStatistics

These are value objects.

Never place the primary model here.

---

## factory.py

Responsible for creating domain models.

Factory should never:

- perform file I/O
- store objects
- execute business logic

Factory only constructs objects.

---

## repository.py

Responsible for storing domain models.

Repository may provide:

- add()
- get()
- exists()
- remove()
- clear()
- count()

Repository should not perform file I/O.

---

## manager.py

Coordinates workflows.

Manager is the public API of a module.

Manager communicates with:

- Factory
- Repository
- IO
- Provider

Manager should not contain low-level implementation details.

---

## io.py

Responsible for reading and writing files.

Examples:

- STEP
- STL
- VTK
- CGNS

IO never contains business logic.

---

## provider.py

Responsible for adapting external software.

Examples:

- OpenCascade
- Gmsh
- OpenFOAM
- SU2

Providers isolate external dependencies.

---

# Dependency Rules

External Software

↓

Provider

↓

IO

↓

Factory

↓

Model

Repository

↓

Manager

The dependency direction must never be reversed.

---

# Domain Rules

Domain models must never depend on:

- OpenCascade
- Gmsh
- OpenFOAM
- NumPy-specific APIs (unless explicitly accepted as part of the domain)
- GUI frameworks

Domain should remain independent.

---

# Naming Conventions

Primary classes:

```
GeometryModel
MeshModel
FieldModel
```

Factories:

```
GeometryFactory
MeshFactory
FieldFactory
```

Repositories:

```
GeometryRepository
MeshRepository
```

Managers:

```
GeometryManager
MeshManager
```

Providers:

```
STEPProvider
GmshProvider
OpenFOAMProvider
```

---

# Testing Rules

Every feature follows:

Architecture

↓

RED

↓

GREEN

↓

REFACTOR

↓

Commit

Never skip RED.

Never write production code before a failing test.

---

# Unit Test Naming

Test files:

```
test_geometry_model.py

test_mesh_repository.py

test_field_manager.py
```

Test functions:

```
test_factory_creates_mesh()

test_repository_adds_model()

test_manager_returns_geometry()
```

Tests should describe behaviour.

---

# Commit Rules

Commit only when:

- all tests pass
- refactoring completed
- feature finished

Keep commits small.

One logical change per commit.

---

# Import Rules

Prefer absolute imports.

Example:

```python
from cfdlab.mesh.model import MeshModel
```

Avoid relative imports unless necessary.

---

# Documentation Rules

Every module should eventually have:

- roadmap
- architecture notes
- unit tests

Documentation is part of the project.

---

# Folder Naming

Use singular module names.

Correct:

```
mesh
field
solver
geometry
```

Avoid:

```
meshes
fields
solvers
```

---

# Future Extensions

New modules should reuse the standard blueprint.

Example:

```
boundary/
material/
physics/
solver/
results/
```

No module should invent a different architecture without a documented reason.

---

# Guiding Philosophy

Build small.

Test everything.

Refactor continuously.

Keep domain independent.

Keep modules consistent.

Prefer simplicity over cleverness.

Consistency is more valuable than complexity.