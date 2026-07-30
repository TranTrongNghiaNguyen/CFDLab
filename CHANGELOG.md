# Changelog

All notable changes to CFDLab are documented here.

---

# v1.1.0 (July 2026)

## Geometry Kernel

### Added

- Airfoil module
- Geometry Analyzer
- Geometry Transform
- Geometry Interpolation
- Geometry Validation
- Geometry Repair
- Airfoil IO

### Testing

- 290 automated tests
- Geometry coverage ~90–100%

### Quality

- Black formatting
- isort
- Ruff
- Coverage

### Notes

Geometry Kernel is now considered stable and frozen.

---

# v1.2.0 (In Development)

The version here is the single source of truth together with `pyproject.toml`;
the two must always agree.

## CAE Orchestrator

A terminal-first orchestrator that drives **external** CAD, meshing, solver, and
post-processing programs from one parametric project file. It performs no
engineering computation itself: no CAD is drawn, no mesh is generated, no
equation is solved. Every program is plugged in declaratively through
`.toml`, so adding a tool means writing its command line, not changing code.

### Added

- **Parametric project file** — `[parameters]`, `[backends]`, `[[nodes]]`;
  values reach each program through `{group.name}` placeholders. Commands never
  pass through a shell, so a parameter value cannot be read as shell code.
- **Dependency graph** — `[[nodes]]` with `depends_on`, `consumes`, `produces`.
  A parameter change re-runs only the affected nodes and everything downstream.
- **Hot-reload** — saving the project file re-runs the affected stages on a
  background thread; `set` at the prompt does the same. A syntactically broken
  save is reported and the session survives.
- **Artifact contracts** — a node that exits 0 without writing its promised file
  is recorded as failed, so a silent license failure cannot poison downstream work.
- **`resume`** — continue an interrupted run from the recorded state instead of
  re-meshing work that already finished. Staleness is judged from signatures and
  output digests, so it works in a fresh process after a crash.
- **`[[loops]]`** — iterate a group of nodes for two-way FSI/CHT coupling, or
  march a fixed number of transient steps. The stop condition is read from the
  file the coupling tool wrote; CFDLab computes no interface residual.
- **Units** — `[units]` declares a unit and range per parameter, so `250 mm`
  reaches a metre-based model as `0.25` and a wrong dimension is refused before
  any program starts.
- **Research runs** — `sweep` (DOE), `converge` (Roache GCI grid convergence),
  and `optimize` (closed-loop design search), each case in its own directory.
- **Streaming logs** — every stage writes stdout/stderr to `logs/` as produced,
  so a long solve can be followed with `tail -f`.
- **Parallel execution** — independent nodes of the same graph wave run
  concurrently via `run -j N`.
- **`doctor`** — pre-flight check that every declared program is found and every
  declared parameter is in range.
- **Backend presets** — ready command templates for FreeCAD, Gmsh, SU2,
  OpenFOAM, and ParaView.

### Packaging

- Console script `cfdlab-orchestrator`, matching the documented
  `python -m cfdlab.orchestrator` entry point.
- The orchestrator is **stdlib-only**. The scientific stack moved to extras
  (`numerical`, `geometry`, `visualization`, `all`), so `pip install cfdlab`
  installs the orchestrator without pulling compiled wheels.
- `py.typed` added; the package ships its type information.

### Testing

- Bilingual user guide (Vietnamese + English) in `docs/orchestrator_guide.md`.
- Full suite green at 2007 tests.

### Fixed

- 22 test functions were indented inside helper classes (`DummyProvider`,
  `DummySolverProvider`, `DummyCase`) in five files, so pytest never collected
  them and they had never run. Moving them to module level revealed that
  `test_write_case` wrote an SU2 deck without `SOLVER` or `MATH_PROBLEM`, which
  `SU2Config.validate()` requires; the test now writes a runnable deck.
- `tests/test_provider_manager.py` referenced `GeometryProvider` and
  `SolverProvider` that were never defined, so those tests would have raised
  `NameError` had they ever been collected. Both helper classes are now present.
- `test_executable.py` asserted that the running interpreter's own name resolves
  on `PATH`. That is a claim about the machine, not about `Executable`: a
  virtualenv exposes `python` only inside its own `bin`, so the test failed on
  any runner where the environment is not activated. It now publishes a
  directory it created itself and probes that.
- The lint job installed `ruff` unpinned, so the gate enforced whatever the
  newest release enforced. Ruff 0.16 widened its default rule set and the job
  went red without a line of code changing. The linters are now pinned and the
  rule set is declared explicitly in `[tool.ruff.lint]`.
- The test job now installs the system libraries the `gmsh` wheel links against
  (`libGLU` and the X11 libraries). They are absent from the runner image, and
  without them `import gmsh` fails and every meshing test errors at collection.
- `.gitignore` listed `results/` unanchored, so the pattern matched at every
  depth and silently excluded `src/cfdlab/results/` — six modules of real source
  that had therefore never been committed. The package worked on a machine where
  the files happened to exist locally and failed everywhere else with
  `ModuleNotFoundError: No module named 'cfdlab.results'`. The output patterns
  are now anchored to the repository root and the missing modules are tracked.
- The hot-reload test wrote the project file with `write_text`, which truncates
  before writing, letting the poller observe a file whose `[workflow]` section
  had momentarily vanished and report a spurious configuration error. It now
  saves the way an editor does, writing a temporary file and renaming it over the
  target, so the read is never torn.
- `SU2Solver.__init__` resolved the `SU2_CFD` path eagerly and raised
  `FileNotFoundError` when the binary was absent, so `SU2Backend()` could not be
  constructed on a machine without SU2 installed. `BackendRegistry` wrapped that
  construction in `except Exception: pass`, so the failure was silent and the
  registry simply came up empty — the first symptom was an unrelated `KeyError`
  from `get("su2")`. The path is now resolved on first use, so constructing the
  backend states an intent to drive SU2 rather than a claim that SU2 is present,
  and the same error still surfaces at the point the executable is needed.
  `_register_defaults` now tolerates only `ImportError`, so a genuinely broken
  backend reports itself instead of disappearing.

## Airfoil Library

### Completed

- AirfoilRecord
- AirfoilDatabase
- AirfoilRepository
- AirfoilDataset
- Search Engine
- Repository File Loading

### In Progress

- Dataset Providers

### Planned

- UIUC Database
- NASA Database
- Search API
- Compare API
- Batch Processing
