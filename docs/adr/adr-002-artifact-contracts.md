# ADR-002: Artifact contracts for silent failure detection

**Status:** Accepted  
**Date:** 2026-07  
**Deciders:** TranTrongNghiaNguyen

---

## Context

CAE programs, particularly commercial ones under license management, sometimes
exit with code 0 without doing any work. A common pattern is:

1. User launches the solver.
2. License server is unavailable.
3. Program prints "License checkout failed" to stderr.
4. Program exits 0.

Without special handling, CFDLab would consider this stage successful, record
it as complete, and allow the next stage to run — against a missing output file.
The downstream stage would then fail with a confusing error (missing mesh file,
missing solution, etc.) that does not point to the license failure.

The same issue occurs when a program silently crashes and writes no output.

---

## Decision

Every workflow node can declare the files it **produces**:

```toml
[[nodes]]
id       = "solve"
backend  = "fluent_backend"
produces = ["fluent_case/results/drag.dat"]
```

After a stage exits with code 0, CFDLab verifies that every file in `produces`
exists. If any file is missing, the stage is recorded as **failed**, regardless
of the exit code.

The error reported is:

```
[solve] FAILED: declared output not found: fluent_case/results/drag.dat
```

---

## Rationale

Exit code 0 means "the process completed without error" from the OS perspective.
For a license-aware program, it may mean "the program started, failed to acquire
a license, printed a message, and cleaned up gracefully." Both look the same to
the OS.

The artifact contract shifts the success criterion from "the process exited 0" to
"the process exited 0 AND wrote what it promised." This is a stronger guarantee
and catches the silent-failure class without requiring program-specific error
parsing.

---

## Consequences

**Positive:**
- Silent license failures are caught immediately and reported at the failing stage.
- Downstream stages are not run against missing inputs.
- The error message names the exact missing file, which aids diagnosis.

**Negative:**
- Users must declare `produces` for each node to benefit from this protection.
  Nodes without `produces` have no contract and silent failures are not detected.
  (The feature is opt-in per node, not mandatory.)

**Design boundary:**
- CFDLab only checks that the file exists. It does not validate the file's
  contents. A program that writes an empty file or a corrupt file will pass
  the contract check.

---

## Related

See `src/cfdlab/orchestrator/artifacts.py` for the implementation.
See also `consumes`: if a declared consumed file does not exist at run time,
the stage is not started and is recorded as failed.
