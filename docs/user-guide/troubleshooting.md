# Troubleshooting

## Diagnosing problems

Always start with `doctor`:

```
cfdlab> doctor
```

Then check the stage log:

```bash
cat logs/<stage>.err.log
cat logs/<stage>.out.log
```

---

## Common errors

### `[stage] NOT FOUND` — program not on PATH

```
[mesh] gmsh_backend -> gmsh (NOT FOUND)
```

**Cause:** The first element of `command` in the backend declaration was not found on PATH.

**Fix:** Add the program's directory to PATH before starting CFDLab:

```bash
export PATH=$PATH:/usr/local/gmsh/bin
cfdlab-orchestrator project.toml
```

Or use the full path in `command`:

```toml
[backends.gmsh_backend]
command = ["/usr/local/gmsh/bin/gmsh", ...]
```

---

### `configuration error: invalid TOML` — syntax error in project.toml

```
configuration error: invalid TOML at line 12: expected '=' but got ','
```

**Cause:** A syntax error in `project.toml`.

**Fix:** Open `project.toml` in an editor with TOML syntax highlighting. Common mistakes:
- Missing `=` in an assignment
- Using `{key: value}` instead of `{key = value}` (TOML uses `=`, not `:`)
- Strings not quoted: `command = [gmsh, ...]` should be `command = ["gmsh", ...]`
- Wrong table header: `[[nodes]]` not `[nodes]`

---

### Stage exits 0 but is recorded as FAILED

```
[solve] FAILED: declared output not found: solve/flow.dat
```

**Cause:** The stage declared `produces = ["solve/flow.dat"]` but the program
exited 0 without writing the file. This is an artifact contract violation.

**Common causes:**
- License checkout failed (program printed an error but exited 0)
- Program ran but crashed silently, leaving no output
- Output was written to a different path than declared

**Fix:** Check the logs:

```bash
cat logs/solve.out.log
cat logs/solve.err.log
```

Look for licence errors, missing input files, or path mismatches.

---

### Stage fails with non-zero exit code

```
[mesh] FAILED (exit code 1)
```

**Fix:** Check the error log:

```bash
cat logs/mesh.err.log
```

Common causes:
- Missing input file (check `consumes` declarations)
- Wrong argument syntax (check `command` array)
- Program crash (stack trace will be in `.err.log`)

---

### `KeyError: 'su2'` — backend registry is empty

This error was fixed in v1.2.0. If you see it, ensure you are running v1.2.0 or later:

```bash
python -c "import cfdlab; print(cfdlab.__version__)"
```

---

### Hot-reload fires on every save but stages are re-running unexpectedly

**Cause:** The watcher triggers on any change to `project.toml`, including whitespace.
CFDLab compares the configuration before and after the change and only re-runs stages
whose parameters actually changed. If stages are re-running when only unrelated
parameters changed, check whether the stage's `stage` field matches the changed
parameter group.

For example, a change to `geometry.chord` triggers nodes with `stage = "cad"`,
and all their dependents. It does not trigger nodes with `stage = "mesh"` unless
they depend on the cad node.

---

### `resume` re-runs a stage that already finished

**Cause:** One of:
1. The output file's contents changed since the last run (digest mismatch).
2. `.cfdlab/state.json` was deleted or corrupted.
3. The stage was not recorded as successful in state (e.g. the previous run
   was interrupted before the state was written).

**Fix:** To force a full re-run from scratch, delete the state:

```bash
rm -rf .cfdlab/
cfdlab-orchestrator project.toml
```

Then `run` (not `resume`).

---

### OpenFOAM: `simpleFoam: command not found`

**Cause:** The OpenFOAM environment was not sourced before starting CFDLab.

**Fix:**

```bash
source /opt/openfoam11/etc/bashrc
cfdlab-orchestrator project.toml
```

Or set the full path in the backend:

```toml
[backends.simplefoam_backend]
command = ["/opt/openfoam11/platforms/linux64GccDPInt32Opt/bin/simpleFoam"]
cwd     = "openfoam_case/"
```

---

### `set` changes a parameter but no stages re-run

**Cause:** The parameter's group does not match any node's `stage`.

For example, `set geometry.chord 1.2` triggers nodes with `stage = "cad"`.
If your workflow uses `[workflow]` (not `[[nodes]]`) and includes a `cad` stage,
it will be triggered. If there is no `cad` stage declared, no node is triggered.

**Fix:** Check that your node's `stage` field matches the parameter group name:

```toml
[[nodes]]
id    = "my_cad_node"
stage = "cad"          # this node is triggered by changes to [parameters.cad.*]
```

If you want a geometry parameter to trigger the mesh stage:

```toml
[parameters.mesh]
chord = 1.0            # put geometry params in the mesh group if mesh needs them
```

---

### `[hot-reload] session continues with the previous configuration`

**Cause:** A save was detected but the new file had a syntax error or a configuration
validation error. The session continues with the last valid configuration.

**Fix:** Fix the TOML error in `project.toml` and save again. The hot-reload will
pick up the corrected file automatically.

---

### `timeout` — stage killed after N seconds

```
[solve] FAILED: process exceeded timeout of 3600 seconds
```

**Cause:** The stage ran longer than the `timeout` declared in its backend.

**Fix:** Increase the timeout:

```toml
[backends.su2_backend]
timeout = 14400    # 4 hours
```

Or remove `timeout` entirely to allow unlimited runtime.

---

### `set geometry.chord 250 mm` — `out of range`

```
ERROR: geometry.chord = 0.25 is outside the declared range [0.5, 5.0]
```

**Cause:** The value, after unit conversion, falls outside the `range` declared in `[units]`.

**Fix:** Either use a value inside the range, or update the range in `project.toml`:

```toml
[units]
geometry.chord = {unit = "m", range = [0.1, 5.0]}   # widened lower bound
```

---

## Collecting diagnostic information

When reporting a problem, include:

```bash
# CFDLab version
python -c "import cfdlab; print(cfdlab.__version__)"

# Python version
python --version

# project.toml contents (remove any credentials)
cat project.toml

# The failing stage's logs
cat logs/<stage>.out.log
cat logs/<stage>.err.log

# State file
cat .cfdlab/state.json
```
