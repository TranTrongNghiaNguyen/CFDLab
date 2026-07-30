# CFDLab CAE Orchestrator

CFDLab is a terminal-first orchestrator. It launches external CAD, meshing, and
solving programs and passes parameters to them. It performs no engineering
computation itself and owns no backend. Every program is connected through a
single generic port: a command template in a TOML project file. Plug a program
in by writing its command; unplug it by deleting the entry. No CFDLab code
changes are ever required.

## How the plug-and-play port works

Each backend is one `command` array — the exact argument vector CFDLab will
launch. Placeholders such as `{geometry.length}` or `{solve.ranks}` are filled
from the `[parameters]` tables before the process starts. Format specs work
(`{mesh.size:.4f}`). Commands are never passed through a shell, so parameter
values can never be interpreted as shell code.

```toml
[parameters.mesh]
size = 0.01

[workflow]
mesh = "mesh_backend"

[backends.mesh_backend]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]
```

## Files here

- `project.toml` — minimal demo using `echo` so you can run it with no software
  installed.
- `project.su2.toml` — connects a CAD program, Gmsh, and **SU2** through the
  same generic port. Replace paths and commands to match your workstation.

## Run

```
export PYTHONPATH=src
python -m cfdlab.orchestrator examples/orchestrator/project.toml
```

Terminal commands inside the REPL:

```
set mesh.size 0.004      # update a parameter; dependent stages re-run
set solve.ranks 8        # only solve and post re-run
show                     # print the full parameter tree
show mesh.size           # print one value
status                   # show which stages are dirty
run                      # run stages that are dirty
run cad mesh solve post  # force specific stages
backends                 # show which backend serves each stage
doctor                   # check that each plugged-in program is found
save                     # write live parameters back to the project file
watch                    # hot-reload: re-run when the saved TOML changes
help                     # list every command
exit
```

## Hot reload

`watch` re-runs only the stages affected by an edit. The dependency chain is
CAD → mesh → solve → post, so changing a geometry parameter re-runs everything,
a mesh parameter re-runs mesh, solve, and post, a solve parameter re-runs solve
and post, and a post parameter re-runs post only. The external programs stay
installed and are simply re-invoked — CFDLab is never restarted.

## Checking your backends

`doctor` (or `python -m cfdlab.orchestrator project.toml --doctor`) reports
whether the first token of each backend command is found on PATH or at the
given path. Use it to confirm a program is correctly plugged in before running.


## Connecting SU2

SU2 is connected exactly like any other program:

```toml
[workflow]
solve = "su2"

# Serial:
[backends.su2]
command = ["SU2_CFD", "case.cfg"]

# Parallel through your MPI launcher:
[backends.su2]
command = ["mpirun", "-np", "{solve.ranks}", "SU2_CFD", "case.cfg"]
```

To point SU2 at a mesh produced by the mesh stage, reference that file in your
`case.cfg` (SU2's `MESH_FILENAME`). CFDLab does not edit SU2 files; it launches
SU2 with the configuration you provide.
