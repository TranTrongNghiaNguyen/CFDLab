# CFDLab Coding Standards

---

# General

- Python 3.12+
- Black
- isort
- Ruff

---

# Type Hints

All public APIs require type hints.

---

# Tests có thể tùy chỉnh số lượng test và chất lượng test 

New features require tests.

Development follows

10 tests

↓

20 tests

↓

30 tests

↓

40 tests

---

# Architecture

Prefer composition.

Avoid duplicated code.

Abstract external libraries.

---

# Stable Modules

Completed phases are frozen.

Bug fixes are allowed.

Feature changes are not.

---

# Naming

Facade

Example

AirfoilDataset

Repository

Example

AirfoilRepository

Provider

Example

UIUCProvider

Database

Example

AirfoilDatabase

Record

Example

AirfoilRecord

---

# Commit Style

One feature

↓

One commit
