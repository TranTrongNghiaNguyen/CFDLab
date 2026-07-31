# Backend SDK

This guide explains how CFDLab's backend system works and how to extend it.

---

## What a backend is

A **backend** in CFDLab is a named command template. It tells CFDLab which
program to launch and how to format its arguments. Nothing more.

```toml
[backends.gmsh_backend]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]
```

There is no backend class, no plugin system, and no registration ceremony.
A backend is a section in `project.toml`. Adding a backend means writing TOML.
Removing one means deleting lines.

---

## Adding a backend for a new program

**All you need** is the program's command-line interface.
The program must:
1. Accept parameters on the command line, through environment variables, or through a configuration file it reads.
2. Exit 0 on success, non-zero on failure.
3. Run without a GUI (headless / batch mode).

If those conditions are met, the program can be connected to CFDLab.

### Example: connecting a custom solver

Suppose you have a solver called `mysolver` that accepts:

```
mysolver --mesh <file> --mach <number> --output <file>
```

Add this to `project.toml`:

```toml
[backends.mysolver_backend]
command = [
  "mysolver",
  "--mesh",   "mesh/wing.su2",
  "--mach",   "{solve.mach}",
  "--output", "solve/results.dat"
]
timeout = 3600

[[nodes]]
id         = "solve"
stage      = "solve"
backend    = "mysolver_backend"
depends_on = ["mesh"]
consumes   = ["mesh/wing.su2"]
produces   = ["solve/results.dat"]
```

That is the entire integration. No Python code required.

---

## The two-step pattern for programs that read config files

Most CAE programs read their configuration from a file, not from command-line
arguments. The standard pattern is a prepare node followed by the solver node:

```
prepare_node → writes config file → solver_node → reads config file → output
```

```toml
[backends.prepare_backend]
command = [
  "python", "scripts/write_cfg.py",
  "--mach",    "{solve.mach}",
  "--alpha",   "{solve.alpha}",
  "--output",  "solve/case.cfg"
]

[backends.solver_backend]
command = ["SU2_CFD", "case.cfg"]
cwd     = "solve/"

[[nodes]]
id       = "prepare"
stage    = "mesh"        # or "solve", depending on what parameters trigger it
backend  = "prepare_backend"
produces = ["solve/case.cfg"]

[[nodes]]
id         = "solve"
stage      = "solve"
backend    = "solver_backend"
depends_on = ["prepare", "mesh"]
consumes   = ["solve/case.cfg", "mesh/wing.su2"]
produces   = ["solve/flow.dat"]
```

---

## Adding a built-in preset template

If you want to contribute a reusable command template that other users can
reference without writing it themselves, add it to the **catalog**:

```python
# src/cfdlab/orchestrator/catalog.py

CATALOG = {
    ...
    "gmsh-step-su2": BackendPreset(
        name="gmsh-step-su2",
        description="Mesh a STEP file with Gmsh and output SU2 format",
        command=["gmsh", "{input}", "-clmax", "{mesh.size}", "-3", "-o", "{output}"],
        required_parameters=["mesh.size"],
    ),
    ...
}
```

A preset is a template with named placeholders. Users instantiate it:

```toml
[backends.mesh_backend]
preset   = "gmsh-step-su2"
input    = "geometry/wing.step"
output   = "mesh/wing.su2"
```

This feature is in `catalog.py`. Follow the existing entries for the data structure.

---

## Programmatic backend (Python API)

If you are driving CFDLab from a Python script rather than a project file,
you can instantiate backends directly:

```python
from cfdlab.backends import BackendRegistry
from cfdlab.backends.backend import Backend

registry = BackendRegistry()

# Access a registered backend
su2 = registry.get("su2")
print(su2.name)    # "su2"

# Register a custom backend
class MyBackend(Backend):
    @property
    def name(self) -> str:
        return "my_solver"

registry.register(MyBackend())
```

The `Backend` abstract class is in `src/cfdlab/backends/backend.py`.

---

## SU2 backend

The `SU2Backend` class in `src/cfdlab/su2/` is the only program-specific backend
that ships with CFDLab. It exists because CFDLab has SU2-specific subpackages
(mesh conversion, config generation) that are tested against a known interface.

`SU2Backend` uses lazy executable resolution: it does not look for `SU2_CFD` at
construction time. It looks for it on first use. This allows the object to be
constructed on machines where SU2 is not installed.

```python
from cfdlab.su2.solver import SU2Solver

solver = SU2Solver()          # does NOT search for SU2_CFD
print(repr(solver))           # SU2Solver(executable='None')

solver.run("euler.cfg")       # searches for SU2_CFD HERE
                              # raises FileNotFoundError if not found
```

See [ADR-001](adr/adr-001-lazy-executable-resolution.md) for the rationale.

---

## Environment variable passing

Use `env` in the backend declaration to pass values through environment variables
instead of command-line arguments:

```toml
[backends.my_backend]
command = ["/opt/legacy/solver"]
env = {
  SOLVER_MACH  = "{solve.mach:.6f}",
  SOLVER_ALPHA = "{solve.alpha:.4f}",
  SOLVER_MESH  = "mesh/wing.su2"
}
```

The `env` table is merged with the parent process environment.
Entries in `env` override existing variables with the same name.
Entries in `env` do not affect unrelated environment variables.

---

## Security considerations

**No shell injection is possible.** CFDLab builds the argument vector from
the `command` array and the parameter values, and passes it directly to
`subprocess.run(cmd, shell=False)`. Parameter values are never concatenated
into a shell command string.

A parameter value `"; rm -rf /"` will be passed as a literal argument to the
program. It cannot be executed as a shell command.

**Environment variable caution.** The `env` table entries are passed as
environment variable values. Some programs may interpret certain environment
variables in dangerous ways. Use `env` only for the specific variables
your program documents as inputs.

**Timeout is not a security boundary.** `timeout` kills the process after N
seconds, but it does not sandbox it. A process can write to any path it has
access to during that time.
