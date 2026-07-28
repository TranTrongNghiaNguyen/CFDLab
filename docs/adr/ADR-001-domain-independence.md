# ADR-001 Domain Independence

## Status

Accepted

---

## Context

CFDLab integrates with several external software packages such as

- OpenCascade
- Gmsh
- OpenFOAM
- SU2

Allowing domain models to depend directly on these libraries would tightly
couple the core architecture to third-party implementations.

This would make testing, maintenance and future replacement difficult.

---

## Decision

Domain models must never depend on external libraries.

External software must be isolated behind Providers and IO classes.

Example

GeometryModel

↓

OCCGeometryAnalyzer

↓

OpenCascade

---

## Consequences

Advantages

- Independent domain layer
- Easier testing
- Better maintainability
- Easier replacement of external software

Trade-offs

- More abstraction
- Slightly more boilerplate