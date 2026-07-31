# ADR-001: Lazy executable resolution in SU2Solver

**Status:** Accepted  
**Date:** 2026-07-30  
**Deciders:** TranTrongNghiaNguyen

---

## Context

`SU2Solver` is a Python class that drives the SU2 CFD solver.
`SU2Backend` wraps `SU2Solver` and is registered in `BackendRegistry`.
`BackendRegistry._register_defaults()` constructs `SU2Backend()` at startup.

The original implementation resolved the `SU2_CFD` executable path in `__init__`:

```python
def __init__(self, executable=None):
    self.executable = executable or self._find_executable()   # raises on missing binary
```

`_find_executable()` searches PATH and `SU2_HOME`. On a machine without SU2,
it raises `FileNotFoundError`.

`_register_defaults()` caught this with `except Exception: pass`, so:
- `SU2Backend()` raised `FileNotFoundError`
- `_register_defaults()` silently swallowed it
- `BackendRegistry` came up empty
- The first symptom was `KeyError("su2")` at a `registry.get("su2")` call,
  far removed from the actual cause, with no traceback pointing to the real issue

This caused CI to fail on runners without SU2 installed. The error message was:
```
src/cfdlab/backends/registry.py:46: KeyError
```

---

## Decision

1. **Defer executable resolution to first use.**
   `SU2Solver` stores the path as `None` at construction. The first access of
   `.executable` (via a property) triggers the search. The search is unchanged;
   only the timing changes.

2. **`__repr__` reads the unresolved field.**
   `repr(solver)` must not trigger a search or raise. It reads `self._executable`,
   not `self.executable`.

3. **Restrict exception handling in `_register_defaults()`.**
   Only `ImportError` is caught. This is the one failure that is legitimately
   expected: the `cfdlab.su2` package may not be installed. Any other exception
   from a constructor is a defect and must propagate.

---

## Rationale

Constructing `SU2Solver` describes an **intent to drive SU2**. It is not a claim
that SU2 is installed. The binary should only be required at the point where it
is actually needed — when the solver is called.

The original `except Exception: pass` turned a broken backend into an empty
registry with no diagnostic information. The fix makes the failure visible where
it belongs (at call time) and removes the silent-failure surface.

---

## Consequences

**Positive:**
- `SU2Backend()` can be constructed on machines without SU2 installed.
- `BackendRegistry` always contains `"su2"`, regardless of PATH.
- Errors appear at the point the executable is needed, with a clear message.
- CI passes on runners without SU2.

**Negative:**
- Code that previously got an error at construction time now gets it later.
  This is intentional: the construction site is not the right place for the check.

**Neutral:**
- `SU2Solver.version()` continues to degrade gracefully to `"Unknown"` if
  `SU2_CFD` is not found.

---

## Test coverage

`tests/test_backend_registry_default.py::test_default_registry_contains_su2_without_su2_installed`
pins the behaviour: the registry must contain `"su2"` even when PATH is empty.
This test is the regression guard for this decision.
