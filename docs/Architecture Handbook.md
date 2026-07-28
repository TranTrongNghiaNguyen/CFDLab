# CFDLab Architecture Handbook

# Chapter 1 — Architecture Overview

> *"Architecture is the set of decisions that are difficult to change later."*

This handbook describes the software architecture of CFDLab.

Unlike API documentation, this document focuses on **why the system is designed this way**, the responsibilities of each architectural component, and the principles that guide future development.

Every contributor is encouraged to read this handbook before implementing new features.

---

# 1. Introduction

CFDLab is an **Engineering Orchestration Platform**.

Its purpose is **not** to replace existing engineering software, but to provide a unified architecture that coordinates specialized tools into a complete engineering workflow.

Instead of implementing CAD kernels, mesh generators, or numerical solvers, CFDLab integrates mature software through a consistent, backend-independent API.

The framework focuses on engineering intent, workflow orchestration, and interoperability.

---

# 2. Design Goals

The architecture is guided by several long-term goals.

## Backend Independence

Engineering logic should never depend directly on a specific backend.

Whether the backend is OpenCascade, Gmsh, OpenFOAM, or another tool should be transparent to the application.

---

## Modularity

Each engineering domain should be implemented as an independent module with a clearly defined responsibility.

Modules should be loosely coupled and highly cohesive.

---

## Extensibility

Adding support for a new backend should require implementing a new Provider rather than modifying existing engineering logic.

The architecture should remain stable as the ecosystem grows.

---

## Maintainability

The system should be easy to understand, test, and evolve over many years.

Architectural clarity is preferred over short-term implementation convenience.

---

## Reproducibility

Engineering workflows should be deterministic and reproducible.

The same project should produce consistent results regardless of execution environment.

---

# 3. Core Philosophy

CFDLab separates engineering intent from engineering implementation.

For example, the application should describe:

- a geometry,
- a mesh,
- a material,
- a boundary condition,
- a simulation,

rather than describing how a particular backend performs these tasks.

This distinction allows engineering workflows to remain stable even when backend software changes.

---

# 4. High-Level Architecture

The overall architecture is organized as follows.

```
User
    │
    ▼
CFDProject
    │
    ▼
Workflow
    │
    ▼
Engineering Domains
    │
    ▼
Managers
    │
    ▼
Repositories
    │
    ▼
Providers
    │
    ▼
External Backends
```

Each layer has a single responsibility and communicates only through well-defined interfaces.

---

# 5. Engineering Domains

CFDLab organizes functionality into engineering domains.

Each domain represents a distinct area of engineering knowledge.

```
CFDProject
│
├── Workflow
├── Geometry
├── Mesh
├── Material
├── Boundary
├── Field
├── Physics
├── Solver
└── Results
```

Each domain is independent and can evolve without affecting unrelated domains.

---

# 6. Layered Architecture

Internally, every domain follows the same layered architecture.

```
Application
      │
      ▼
Domain
      │
      ▼
Infrastructure
      │
      ▼
Backend
```

Each layer depends only on the layers below it through abstractions.

Direct dependencies between unrelated layers are prohibited.

---

# 7. Engineering Workflow

A typical engineering workflow is represented as:

```
Import Geometry
        │
        ▼
Geometry
        │
        ▼
Mesh
        │
        ▼
Physics
        │
        ▼
Simulation
        │
        ▼
Results
```

The workflow remains consistent regardless of the backend performing each step.

---

# 8. Architectural Principles

Every architectural decision in CFDLab follows these principles.

## Single Responsibility

Each component has one clear purpose.

---

## Separation of Concerns

Business logic, persistence, and backend integration remain independent.

---

## Dependency Inversion

High-level engineering modules depend on abstractions rather than concrete implementations.

---

## Open for Extension

The architecture should support new capabilities through extension rather than modification.

---

## Stable Interfaces

Public interfaces should change much less frequently than their implementations.

---

# 9. Project Structure

The repository is organized into several major areas.

```
CFDLab/
│
├── src/
├── include/
├── tests/
├── docs/
├── examples/
├── plugins/
└── tools/
```

Each directory serves a distinct architectural purpose.

---

# 10. What CFDLab Is

CFDLab is:

- an Engineering Orchestration Platform,
- a backend-independent engineering framework,
- a workflow engine,
- an integration platform,
- an extensible software architecture.

---

# 11. What CFDLab Is Not

CFDLab is not:

- a CFD solver,
- a CAD kernel,
- a mesh generator,
- a visualization application,
- a replacement for existing engineering software.

Its role is orchestration rather than computation.

---

# 12. Intended Audience

This handbook is written for:

- core developers,
- module maintainers,
- backend integrators,
- plugin developers,
- contributors,
- software architects.

It assumes basic familiarity with object-oriented programming and engineering software development.

---

# 13. Reading Guide

The recommended reading order is:

1. Architecture Overview
2. Clean Architecture
3. Domain Model
4. Project Architecture
5. Module Architecture
6. Provider Architecture
7. Repository Pattern
8. Manager Pattern
9. Workflow
10. Plugin System
11. Dependency Rules
12. Object Lifecycle
13. Coding Guidelines

Each chapter builds upon the concepts introduced in the previous chapters.

---

# Summary

CFDLab is designed around a simple but powerful idea:

> Engineering software should collaborate through stable abstractions rather than direct dependencies.

By separating engineering intent from backend implementation, the framework remains modular, extensible, and maintainable while supporting an evolving ecosystem of engineering tools.

This principle serves as the foundation for every architectural decision described in the following chapters.


# Chapter 2 — Design Philosophy

> *"Good software architecture is not defined by the technologies it uses, but by the responsibilities it separates."*

This chapter describes the design philosophy behind CFDLab.

Rather than focusing on implementation details, it explains the principles that guide every architectural decision throughout the project.

These principles should remain stable even as technologies, programming languages, and backend software evolve.

---

# 1. Introduction

Every software project is built upon a set of assumptions.

Some projects optimize for execution speed.

Some optimize for simplicity.

Some optimize for rapid development.

CFDLab is designed to optimize for **long-term maintainability, extensibility, and engineering interoperability**.

Every architectural decision should support these goals.

---

# 2. Engineering Before Software

CFDLab models engineering concepts before software implementations.

For example, engineers think in terms of:

- Geometry
- Materials
- Boundary Conditions
- Meshes
- Physics
- Simulations

They do not think in terms of:

- TopoDS_Shape
- fvMesh
- volScalarField
- polyMesh

Those are implementation details belonging to specific software.

CFDLab should represent engineering knowledge, not backend APIs.

---

# 3. Orchestration Instead of Computation

The primary responsibility of CFDLab is coordination.

External software performs engineering computations.

CFDLab organizes these computations into a consistent workflow.

Instead of implementing another CFD solver, CAD kernel, or mesh generator, the framework orchestrates specialized tools.

This philosophy minimizes duplicated effort while leveraging mature engineering software.

---

# 4. Stable Abstractions

Engineering concepts evolve much more slowly than software libraries.

For example, the concept of a "Boundary Condition" has existed for decades.

Specific implementations inside OpenFOAM or another solver may change over time.

Therefore, engineering abstractions should remain stable while backend implementations remain replaceable.

---

# 5. Separation of Responsibilities

Every component should have one clear responsibility.

Examples include:

- Geometry manages geometry.
- Mesh manages discretization.
- Physics manages engineering models.
- Solver coordinates execution.
- Results manage simulation outputs.

Responsibilities should not overlap.

---

# 6. Backend Independence

No engineering module should depend directly on backend software.

Instead, communication always passes through Providers.

```
Geometry

↓

GeometryProvider

↓

Backend
```

The engineering model remains unchanged even if the backend changes.

---

# 7. Modularity

Each engineering domain should evolve independently.

Adding functionality to one module should not require modifying unrelated modules.

This principle reduces coupling and simplifies testing.

---

# 8. Extensibility

CFDLab should grow by extension rather than modification.

Adding a new solver should require implementing a new Provider.

Existing engineering modules should remain unchanged.

---

# 9. Simplicity

Architectural simplicity is preferred over unnecessary flexibility.

Abstractions should exist only when they solve a real engineering problem.

The framework should avoid accidental complexity.

---

# 10. Documentation as Architecture

Documentation is considered part of the architecture.

Every important architectural decision should be recorded before implementation.

Documentation evolves together with the code.

Outdated documentation is considered a defect.

---

# 11. Long-Term Thinking

Many software projects are optimized for their first release.

CFDLab is optimized for long-term evolution.

Architectural decisions should still make sense five or ten years from now.

Whenever possible, choose solutions that preserve future flexibility.

---

# 12. Guiding Principles

Every future contribution should respect the following principles.

- Model engineering, not software.
- Orchestrate instead of compute.
- Separate responsibilities clearly.
- Prefer stable abstractions.
- Extend instead of modify.
- Keep modules independent.
- Document architectural decisions.
- Design for the long term.

---

# Summary

The philosophy of CFDLab can be summarized in one sentence:

> CFDLab exists to organize engineering knowledge and workflows, while specialized software performs the underlying engineering computations.

This philosophy forms the foundation for every architectural pattern introduced in the following chapters.


README.md
        │
        ▼
ROADMAP.md
        │
        ▼
PROJECT_STATE.md
        │
        ▼
Architecture Handbook
        │
        ▼
ADR
        │
        ▼
Implementation
        │
        ▼
Tests



Mình đề xuất cách làm như các dự án lớn

Thay vì dựa vào "trí nhớ của ChatGPT", chúng ta sẽ dựa vào tài liệu của dự án.
CFDLab/
│
├── README.md
├── ROADMAP.md
│
├── docs/
│   ├── architecture/
│   ├── development/
│   ├── adr/
│   └── ...
│
└── src/


Architecture Handbook như sau
Architecture Handbook

Part I
Foundations

Chapter 1
Architecture Overview

Chapter 2
Design Philosophy

Chapter 3
Clean Architecture

-------------------------

Part II
Core Architecture

Chapter 4
Engineering Domain Model

Chapter 5
Project Architecture

Chapter 6
Module Architecture

-------------------------

Part III
Infrastructure

Chapter 7
Provider Pattern

Chapter 8
Repository Pattern

Chapter 9
Manager Pattern

-------------------------

Part IV
Runtime

Chapter 10
Workflow Engine

Chapter 11
Plugin System

Chapter 12
Object Lifecycle

-------------------------

Part V
Development

Chapter 13
Dependency Rules

Chapter 14
Coding Guidelines

Chapter 15
ADR

Why?

↓

What?

↓

How?

↓

Example


đề xuất chia tài liệu thành 3 tầng
CFDLab/
│
├── README.md
│
├── ROADMAP.md              ← Vision (Why)
│
├── docs/
│   │
│   ├── architecture/       ← How
│   │
│   ├── development/        ← Development Rules
│   │
│   ├── tutorials/          ← User Guide
│   │
│   ├── examples/           ← Examples
│   │
│   └── adr/                ← Architecture Decisions
│
└── src/