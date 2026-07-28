# CFDLab Architecture

## Design Principles

CFDLab follows:

- Clean Architecture
- SOLID
- Test-Driven Development
- Separation of Concerns

---

# Module Blueprint

Every module follows the same structure.

module/

    model.py
    factory.py
    repository.py
    manager.py
    io.py
    provider.py

    models/

---

## Responsibilities

### Model

Domain entity.

Contains only domain data.

Never depends on external libraries.

---

### Factory

Creates domain models.

Contains object construction logic.

---

### Repository

Stores and retrieves domain models.

Acts as in-memory storage.

---

### Manager

Coordinates workflows.

Contains business logic.

Never performs file I/O.

---

### IO

Responsible for reading and writing files.

No business logic.

---

### Provider

Adapter between external software and CFDLab.

Examples:

- STEP
- IGES
- STL
- Gmsh
- OpenFOAM
- CGNS

---

## Dependency Rules

External Libraries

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

Only Provider communicates with external software.

Domain never depends on external libraries.