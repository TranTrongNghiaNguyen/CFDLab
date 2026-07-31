# Quick start

This guide gets you from zero to a running project in five minutes.
No CAE software is required — the demo uses `echo` as a placeholder backend.

---

## Step 1 — Install CFDLab

```bash
pip install cfdlab
```

---

## Step 2 — Create a project file

Create a file named `project.toml` in a new directory:

```toml
# project.toml

[parameters.geometry]
length = 1.0
height = 0.2

[parameters.mesh]
size = 0.01

[parameters.solve]
mach    = 0.3
iterations = 500

[workflow]
cad   = "cad_backend"
mesh  = "mesh_backend"
solve = "solver_backend"

[backends.cad_backend]
command = ["echo", "CAD: length={geometry.length} height={geometry.height}"]

[backends.mesh_backend]
command = ["echo", "MESH: size={mesh.size}"]

[backends.solver_backend]
command = ["echo", "SOLVE: mach={solve.mach} iterations={solve.iterations}"]
```

This project defines three stages (CAD → mesh → solve), each mapped to a backend.
The backends here use `echo` so the project runs without any CAD or solver installed.

---

## Step 3 — Start the orchestrator

```bash
cfdlab-orchestrator project.toml
```

You will see the interactive prompt:

```
CFDLab Orchestrator v1.2.0
Project: project.toml
cfdlab>
```

---

## Step 4 — Check your setup

```
cfdlab> doctor
```

`doctor` verifies that every program declared in your backends is reachable:

```
[cad]   cad_backend   -> echo (ok: /usr/bin/echo)
[mesh]  mesh_backend  -> echo (ok: /usr/bin/echo)
[solve] solver_backend -> echo (ok: /usr/bin/echo)
```

---

## Step 5 — Run the pipeline

```
cfdlab> run
```

CFDLab resolves the dependency order and runs CAD → mesh → solve in sequence:

```
[cad]   CAD: length=1.0 height=0.2          ✓  0.01s
[mesh]  MESH: size=0.01                      ✓  0.01s
[solve] SOLVE: mach=0.3 iterations=500       ✓  0.01s
```

---

## Step 6 — Change a parameter

```
cfdlab> set mesh.size 0.005
```

CFDLab identifies which stages are affected. `mesh.size` belongs to the `mesh` stage,
so only `mesh` and `solve` re-run. The `cad` stage output is unchanged and is not repeated.

```
[mesh]  MESH: size=0.005                     ✓  0.01s
[solve] SOLVE: mach=0.3 iterations=500       ✓  0.01s
```

---

## Step 7 — Exit

```
cfdlab> exit
```

---

## Next: replace echo with real programs

The project above works with any program that accepts parameters on the command line.
Replace the `echo` commands with real tool invocations:

```toml
# Before
[backends.mesh_backend]
command = ["echo", "MESH: size={mesh.size}"]

# After — Gmsh
[backends.mesh_backend]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]
```

See [Connecting open-source software](connecting-opensource.md) and
[Connecting commercial software](connecting-commercial.md) for ready-to-use
command templates for common CAE programs.

---

## Further reading

| Guide | What it covers |
|---|---|
| [Project layout](project-layout.md) | Directory structure, file naming |
| [Workflow guide](workflow.md) | How the dependency graph works, hot-reload, resume |
| [Configuration reference](configuration.md) | Every field in `project.toml` |
| [CLI reference](cli.md) | Every prompt command |
