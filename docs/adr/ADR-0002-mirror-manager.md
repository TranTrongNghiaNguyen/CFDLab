# ADR-0002: MirrorManager as Workflow Orchestrator

## Status

Accepted

## Context

Resolving an airfoil may require several steps:

- Search local providers
- Download remotely
- Cache downloaded files
- Reload metadata

These steps should not be implemented inside providers.

## Decision

MirrorManager coordinates the complete workflow.

Responsibilities:

- Provider priority
- Local-first strategy
- Remote fallback
- Cache registration
- Reload after download

Providers remain independent.

## Consequences

Benefits:

- Centralized workflow.
- Providers remain simple.
- Easy to extend.

Trade-offs:

- One orchestrator object.