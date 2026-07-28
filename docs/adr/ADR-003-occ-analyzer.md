# ADR-003 OpenCascade Analyzer

## Status

Accepted

---

## Context

GeometryModel originally exposed geometry calculations directly.

Example

model.bounding_box()

This couples the domain to OpenCascade.

---

## Decision

Geometry calculations are delegated to OCCGeometryAnalyzer.

GeometryModel

↓

OCCGeometryAnalyzer

↓

OpenCascade

---

## Consequences

Advantages

- Pure domain model

- Better testability

- OpenCascade isolated

- Easier future replacement

Trade-offs

Requires an additional abstraction layer.