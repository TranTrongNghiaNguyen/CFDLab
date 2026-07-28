# ADR-0003: Download Resolution Pipeline

## Status

Accepted

## Context

Missing airfoils should be downloaded automatically whenever possible.

The user should not need to know whether an airfoil is local or remote.

## Decision

MirrorManager performs the following pipeline:

Local Providers

↓

Download Manager

↓

Cache Manager

↓

Reload Record

↓

Return AirfoilRecord

## Consequences

Benefits:

- Transparent download.
- Automatic cache population.
- Unified API.

Trade-offs:

- Slightly more orchestration logic.