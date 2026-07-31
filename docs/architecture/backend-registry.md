# Backend registry

**Source:** `src/cfdlab/backends/registry.py`, `src/cfdlab/backends/backend.py`

---

## Purpose

The backend registry maintains the set of available solver backends.
A backend wraps a specific external program (SU2, Gmsh, etc.) with a
Python interface for cases where CFDLab needs programmatic access beyond
simple command-line dispatch.

The registry is distinct from the `[backends]` section in `project.toml`.
`project.toml` backends are command templates for any program.
The registry is for Python-integrated backends where CFDLab has first-class
support (config generation, mesh conversion, etc.).

---

## Backend abstract class

```python
class Backend(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for this backend."""
        ...
```

Concrete backends implement `name` and may add program-specific methods
(e.g. `SU2Backend.run(config_path)`, `SU2Backend.version()`).

---

## BackendRegistry

```python
registry = BackendRegistry()

registry.names()      # ["su2"]
registry.get("su2")   # SU2Backend instance
registry.register(MyBackend())
```

`_register_defaults()` is called in `__init__` and registers all built-in
backends. It catches only `ImportError` — the expected case when an optional
package (e.g. `cfdlab.su2`) is not installed.

Any other exception from a constructor propagates. This ensures that a broken
backend (one that raises at construction time for any reason other than a
missing import) is visible immediately rather than silently absent.

---

## SU2 backend

`SU2Backend` is the only built-in backend that ships with CFDLab.
It wraps `SU2Solver`, which provides:
- `run(config_path)` — execute `SU2_CFD <config>`
- `version()` — return the SU2 version string (degrades to `"Unknown"`)

`SU2Solver` uses **lazy executable resolution** (see ADR-001):
the `SU2_CFD` binary is not located at construction time, only on first use.
This allows `SU2Backend` to be registered on machines without SU2 installed.

```python
solver = SU2Solver()       # OK even if SU2_CFD is not installed
solver.run("case.cfg")     # raises FileNotFoundError here if SU2_CFD absent
```

---

## Adding a built-in backend

1. Create a class in `src/cfdlab/<program>/backend.py` that inherits from `Backend`.
2. Implement the `name` property.
3. In `BackendRegistry._register_defaults()`, import the class and register it.

```python
def _register_defaults(self):
    try:
        from cfdlab.su2 import SU2Backend
    except ImportError:
        return
    self.register(SU2Backend())

    try:
        from cfdlab.openfoam import OpenFOAMBackend
    except ImportError:
        return
    self.register(OpenFOAMBackend())
```

Each import is wrapped in its own `try/except ImportError` so that a missing
optional package does not prevent other backends from registering.

---

## Relationship to project.toml backends

| | `BackendRegistry` | `project.toml [backends]` |
|---|---|---|
| What it is | Python class instance | TOML command template |
| Who creates it | CFDLab source code | User |
| Purpose | Programmatic access (run, version, mesh conversion) | Launch an external process with parameters |
| Required for orchestration | No | Yes |
| Adding new programs | Requires Python code | Requires TOML only |

Most users never interact with `BackendRegistry` directly.
The orchestrator uses `project.toml` backends for all process dispatch.
`BackendRegistry` is used by subpackages (e.g. `cfdlab.su2`) that need
to drive a solver programmatically from Python.
