# User guide

CFDLab is a CAE orchestration platform. You declare parameters and the programs
to run; CFDLab resolves dependencies, passes parameters to each program, and
re-runs only what changed.

## Guides in this section

| Guide | What it covers |
|---|---|
| [Installation](installation.md) | System requirements, pip install options, verifying the install |
| [Quick start](quickstart.md) | Run your first project in five minutes |
| [Project layout](project-layout.md) | Directory structure, project file organisation, logs, state files |
| [Workflow](workflow.md) | Parameters, dependency graph, artifact contracts, hot-reload, resume, loops, studies |
| [Configuration reference](configuration.md) | Every field in `project.toml` with type, default, and examples |
| [CLI reference](cli.md) | Every interactive command and non-interactive flag |
| [Connecting open-source software](connecting-opensource.md) | Gmsh, SU2, OpenFOAM, FreeCAD, CalculiX, ParaView, preCICE |
| [Connecting commercial software](connecting-commercial.md) | ANSYS Fluent, Mechanical, ICEM; NX; STAR-CCM+; Abaqus; Pointwise; Tecplot |
| [Code reference](code-reference.md) | Reusable project file patterns and scripting snippets |
| [Troubleshooting](troubleshooting.md) | Common errors and how to fix them |

## Key concepts

**CFDLab does not compute.** It does not draw CAD, generate meshes, or solve equations.
It calls external programs (Gmsh, SU2, OpenFOAM, Fluent, ...) and passes parameters to them.
Those programs perform the engineering computation.

**A backend is a command template.** Every external program is declared as a list of
strings in `project.toml`. CFDLab substitutes `{group.name}` placeholders with
parameter values and launches the process. No CFDLab source code changes are required
to add or remove a tool.

**Commands run directly, not through a shell.** Parameter values cannot be interpreted
as shell code, so injection attacks are not possible.

**Artifact contracts detect silent failures.** A stage that exits 0 but does not write
its declared output files is recorded as failed. This catches license failures where the
program opens, prints its banner, and exits successfully without doing any work.
