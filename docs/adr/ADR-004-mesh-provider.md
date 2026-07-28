# ADR-004 Mesh Provider Architecture

## Status

Accepted

---

## Context

CFDLab should support multiple mesh formats.

Examples

- Gmsh
- OpenFOAM
- CGNS
- VTK

Embedding all parsing logic into MeshIO would violate the Single
Responsibility Principle.

---

## Decision

MeshIO coordinates file access.

Individual Providers perform format-specific conversions.

Example

MeshIO

↓

GmshProvider

↓

MeshFactory

↓

MeshModel

---

## Consequences

Advantages

- Easy to extend

- Supports new mesh formats

- Cleaner architecture

Trade-offs

Additional classes are required.