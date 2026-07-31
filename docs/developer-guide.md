# Developer guide

This guide is for contributors and people maintaining CFDLab.

---

## Setting up a development environment

```bash
git clone https://github.com/TranTrongNghiaNguyen/CFDLab.git
cd CFDLab
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[all]"
```

Verify:

```bash
pytest tests/ -q          # 2007 tests, all green
ruff check src/           # no lint errors
mypy src/cfdlab/          # no type errors
```

---

## Project structure

```
src/cfdlab/
├── orchestrator/     # The terminal CAE orchestrator (primary product)
│   ├── cli.py        # Entry point: cfdlab-orchestrator
│   ├── engine.py     # Execution engine
│   ├── config.py     # project.toml parser
│   ├── graph.py      # Dependency DAG
│   ├── scheduler.py  # Parallel execution
│   ├── artifacts.py  # Digest tracking
│   ├── state.py      # Resume state
│   ├── watch.py      # Hot-reload watcher
│   ├── loops.py      # FSI/CHT/transient loops
│   ├── study.py      # Parametric sweep
│   ├── convergence.py # GCI grid convergence
│   ├── optimize.py   # Design optimization
│   └── ...
├── airfoil/          # Airfoil library
├── cad/              # CAD model abstraction
├── mesh/             # Mesh abstraction
├── su2/              # SU2 driver
├── backends/         # Backend registry
└── ...
```

---

## Coding conventions

### Module structure

Every module follows this layout, in this order:

1. Module docstring
2. `from __future__ import annotations`
3. Standard library imports
4. Third-party imports (if any; guarded by `TYPE_CHECKING` where possible)
5. Internal imports
6. Module-level constants
7. Exceptions
8. Dataclasses / value objects
9. Interfaces / abstract base classes
10. Implementations
11. Factory functions / module-level helpers

No circular imports. If A and B both need C, extract C into its own module.

### Naming

| Item | Convention |
|---|---|
| Classes | `PascalCase` |
| Functions, methods | `snake_case` |
| Constants | `UPPER_SNAKE_CASE` |
| Private attributes | `_leading_underscore` |
| Type variables | `T`, `ConfigT`, etc. |

### Type annotations

All public functions must have full type annotations.
Use `from __future__ import annotations` at the top of every file.
Do not use `Any` unless there is no alternative.

### Error handling

- Raise specific, informative exceptions. Never `raise Exception("message")`.
- Define domain exceptions in the module where they originate.
- Do not catch `Exception` broadly unless you are at a boundary (CLI entry point,
  hot-reload handler). When you must, re-raise or log with full context.
- Never swallow exceptions silently. The `except Exception: pass` pattern is
  explicitly prohibited (see ADR-001).

### Docstrings

All public classes and functions must have a docstring.
Format: plain text first line (summary), blank line, then details if needed.

```python
def topological_order(self) -> list[WorkflowNode]:
    """Return nodes in topological order.

    Raises WorkflowGraphError if the graph contains a cycle.
    The ordering is deterministic for a given set of nodes.
    """
```

---

## Testing

### Running the tests

```bash
pytest tests/ -q
pytest tests/ -q -k "orchestrator"    # filter by keyword
pytest tests/test_orchestrator.py -v  # single file, verbose
```

### Test strategy

- Every public function has a unit test.
- Integration tests live in `tests/integration/`.
- Tests that require external programs (Gmsh, SU2) are decorated with
  `@pytest.mark.skipif(shutil.which("gmsh") is None, reason="gmsh not installed")`.
- Tests do not depend on PATH or environment variables unless that is
  explicitly what they are testing.

### Writing tests

Follow the Arrange-Act-Assert pattern:

```python
def test_workflow_graph_topological_order():
    # Arrange
    nodes = [
        WorkflowNode(id="cad",  stage=Stage.CAD,  backend="b"),
        WorkflowNode(id="mesh", stage=Stage.MESH, backend="b", depends_on=("cad",)),
    ]
    graph = WorkflowGraph(nodes)

    # Act
    order = graph.topological_order()

    # Assert
    assert [n.id for n in order] == ["cad", "mesh"]
```

Tests must not write to the filesystem outside of `tmp_path` (pytest fixture).
Tests must not make network requests.
Tests must not start real external processes unless isolated with fixtures.

### Test file naming

`tests/test_<module>.py` for unit tests.
`tests/integration/test_<workflow>.py` for integration tests.

### Regression tests

When fixing a bug, add a test that would have caught it.
The test name should describe the failure mode it prevents:

```python
def test_default_registry_contains_su2_without_su2_installed(monkeypatch):
    """Regression: registry was empty when SU2_CFD was not on PATH."""
    monkeypatch.setenv("PATH", "")
    monkeypatch.delenv("SU2_HOME", raising=False)
    assert "su2" in BackendRegistry().names()
```

---

## Linting and type checking

```bash
ruff check src/
mypy src/cfdlab/ --strict
```

Both are pinned in `requirements/development.txt`.
Do not upgrade them without updating `[tool.ruff.lint]` and the mypy configuration
simultaneously. An unpinned linter will fail CI when it gains new rules.

---

## Architecture decisions

The `docs/adr/` directory contains Architecture Decision Records (ADRs) for
significant design choices. Read the relevant ADRs before making changes that
touch those areas:

| ADR | Topic |
|---|---|
| [ADR-001](adr/adr-001-lazy-executable-resolution.md) | Lazy executable resolution in `SU2Solver` |
| [ADR-002](adr/adr-002-artifact-contracts.md) | Artifact contracts for silent failure detection |
| [ADR-003](adr/adr-003-stdlib-only-core.md) | Stdlib-only orchestrator core |
| [ADR-004](adr/adr-004-toml-project-file.md) | TOML as the project file format |

---

## Adding a new orchestrator feature

1. Write the test first (RED).
2. Implement the feature (GREEN).
3. If the feature is a new command, add it to `cli.py` `_dispatch` table.
4. If the feature adds new fields to `project.toml`, add them to `config.py`
   and document them in `docs/user-guide/configuration.md`.
5. Update `CHANGELOG.md` under the current in-development version section.
6. Ensure `pytest tests/ -q` is still green.

---

## Adding support for a new CAE program

CFDLab does not contain program-specific code for supported tools.
The programs are declared in `project.toml` by users.

If you want to add a **built-in preset template** (a default command template
that users can reference by name), add it to `src/cfdlab/orchestrator/catalog.py`.

See [Backend SDK](backend-sdk.md) for the full guide.

---

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <summary>

[optional body]
```

Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `ci`, `build`.

Examples:

```
fix(su2): locate SU2_CFD on first use, not at construction
feat(orchestrator): add [[loops]] for FSI/CHT coupling
test(registry): add regression test for empty PATH
docs(user-guide): add connecting-commercial.md
ci: pin ruff to 0.11.10
```

---

## Branching strategy

- `master` — always releasable. Never commit directly.
- `feature/<name>` — feature development.
- `fix/<name>` — bug fixes.
- `release/<version>` — release preparation.

All branches are merged to `master` via pull request after CI passes.
Use `--ff-only` for releases to preserve CI-verified commit hashes.

---

## CI

The CI workflow runs on every push to every branch.
See `.github/workflows/ci.yml` for the full configuration.

Five jobs must pass before a release branch is merged:
- tests (Python 3.12)
- tests (Python 3.13)
- lint
- orchestrator-install
- dist

See [Release guide](release-guide.md) for the full release process.
