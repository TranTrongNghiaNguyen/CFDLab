# ADR-002 Standard Module Blueprint

## Status

Accepted

---

## Context

Different module layouts quickly become inconsistent as the project grows.

A common architecture is required.

---

## Decision

Every CFDLab module follows the same blueprint.

module/

    model.py
    factory.py
    repository.py
    manager.py
    io.py
    provider.py

    models/

The primary entity always lives in model.py.

Secondary value objects live inside models/.

---

## Consequences

Advantages

- Consistent project structure

- Faster onboarding

- Easier navigation

- Easier maintenance

Trade-offs

Some modules may contain empty files until features are implemented.