# ADR-0004: Canonical Airfoil Naming

## Status

Accepted

## Context

Different datasets use different naming conventions:

NACA2412.dat

NACA2412.DAT

NACA-2412.dat

NACA_2412.dat

NACA 2412.dat

All of these represent the same airfoil.

## Decision

All lookups use a canonical normalized name.

Normalization performs:

- lowercase conversion
- extension removal
- separator removal
- whitespace removal

Canonical example:

naca2412

The original filename is preserved for display.

## Consequences

Benefits:

- Reliable lookup.
- Cross-platform consistency.
- Independent from filesystem conventions.

Trade-offs:

- Additional normalization step.