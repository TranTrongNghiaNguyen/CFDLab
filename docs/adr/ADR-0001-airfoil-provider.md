# ADR-0001: Airfoil Provider Architecture

## Status

Accepted

## Context

CFDLab must support loading airfoils from multiple sources:

- Local folders
- UIUC database
- NASA database
- AirfoilTools
- G2Aero
- User-defined libraries
- Future providers

The rest of the system should not depend on the implementation details of any specific source.

## Decision

Introduce a Provider abstraction.

Each provider implements the same interface:

- exists(name)
- load_record(name)

Providers are aggregated through MultiProvider.

## Consequences

Benefits:

- Easy to add new providers.
- No changes required in AirfoilDataset.
- Uniform API.

Trade-offs:

- Slightly more abstraction.
- One additional layer of delegation.