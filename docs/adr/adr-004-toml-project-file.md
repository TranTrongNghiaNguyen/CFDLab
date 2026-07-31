# ADR-004: TOML as the project file format

**Status:** Accepted  
**Date:** 2026-07  
**Deciders:** TranTrongNghiaNguyen

---

## Context

CFDLab needs a format for the project file. The file must:
- Declare parameters (typed key-value pairs)
- Declare backends (command arrays)
- Declare workflow nodes (tables with arrays of values)
- Be writable by hand without a special tool
- Support comments (so users can annotate their project files)
- Be parseable without third-party dependencies

The candidates considered were TOML, YAML, and JSON.

---

## Decision

Use **TOML** (`project.toml`), parsed by Python's standard library `tomllib`
(available since Python 3.11).

---

## Rationale

| Criterion | TOML | YAML | JSON |
|---|---|---|---|
| Standard library parser | Yes (3.11+) | No | Yes |
| Supports comments | Yes | Yes | No |
| Human-writable | Yes | Yes | Marginal |
| Array of tables (`[[nodes]]`) | Natural | Awkward | Verbose |
| No significant whitespace gotchas | Yes | No | Yes |
| Command arrays as literals | `["gmsh", "-clmax", "0.01"]` | `[gmsh, -clmax, "0.01"]` | `["gmsh", "-clmax", "0.01"]` |

YAML's significant whitespace has caused real production issues in tools that
use YAML for configuration (Docker Compose, Kubernetes). TOML avoids this.

JSON does not support comments, making it unsuitable for project files that
users will annotate with context (units, notes, version history).

TOML's `[[arrays of tables]]` syntax maps naturally onto the `[[nodes]]`
declaration structure.

`tomllib` has been in the standard library since Python 3.11. CFDLab requires
Python 3.12, so it is always available without installing `tomli`.

---

## Consequences

**Positive:**
- No parser dependency.
- Users can annotate their project files with comments.
- `[[nodes]]` syntax is clean and readable.
- TOML is increasingly familiar to Python developers (`pyproject.toml`).

**Negative:**
- TOML does not support multi-line strings as naturally as YAML.
  Long command arrays span multiple lines with TOML's array continuation syntax,
  which is readable but slightly verbose.
- TOML is not as widely known as YAML outside the Python ecosystem.

**Neutral:**
- `tomllib` is read-only. CFDLab never writes to `project.toml` programmatically.
  The `set` command updates in-memory state; it does not rewrite the file.
  This is by design: users own their project files.
