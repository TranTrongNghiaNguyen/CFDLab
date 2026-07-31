# Release guide

This document describes the full release process for CFDLab.
Follow every step in order. Do not skip the verification steps.

---

## Overview

```
CI (all jobs green on the release branch)
          │
          ▼
   Merge to master (fast-forward)
          │
          ▼
   Tag the release
          │
          ▼
   Build sdist + wheel
          │
          ▼
   twine check (both artifacts)
          │
          ▼
   Upload to TestPyPI
          │
          ▼
   Fresh install verification from TestPyPI
          │
          ▼
   Upload to PyPI (production — irreversible)
          │
          ▼
   Create GitHub Release from tag
          │
          ▼
   Delete the release branch
```

---

## Pre-release checklist

Before starting the release process:

- [ ] All CI jobs are green on the release branch
- [ ] Version number is updated in `pyproject.toml`
- [ ] `CHANGELOG.md` has an entry for the new version with the correct version number
- [ ] README.md shows the correct version
- [ ] No uncommitted changes in the working tree (`git status --porcelain` returns empty)

---

## Step 1 — Verify CI is green

Open the pull request / branch on GitHub and confirm all 5 CI jobs pass:
- tests (Python 3.12)
- tests (Python 3.13)
- lint
- orchestrator-install
- dist

If any job is red, fix it on the branch before proceeding.

---

## Step 2 — Merge to master (fast-forward only)

```bash
git checkout master
git merge --ff-only release/<version>
```

Use `--ff-only`. This preserves the exact commit hashes that CI verified.
A merge commit would be a new commit that CI has never tested.

Confirm master points to the same commit CI verified:

```bash
git rev-parse --short HEAD
git rev-parse --short origin/release/<version>   # must match
```

---

## Step 3 — Create an annotated tag

```bash
git tag -a v<version> -m "CFDLab v<version>"
```

Annotated tags (not lightweight tags) are required. They appear on the GitHub
Releases page and carry a separate timestamp.

Confirm the tag points to the correct commit:

```bash
git rev-parse --short v<version>^{commit}    # must match master
```

---

## Step 4 — Push master and tag

```bash
git push origin master
git push origin v<version>
```

Confirm both reached the remote:

```bash
git ls-remote --heads origin master
git ls-remote --tags origin v<version>
```

---

## Step 5 — Build distribution artifacts

```bash
rm -rf dist/
python -m build --outdir dist .
```

Verify:

```bash
ls dist/
# cfdlab-<version>-py3-none-any.whl
# cfdlab-<version>.tar.gz
```

Note the SHA-256 digests:

```bash
sha256sum dist/*
```

Keep these values — you will cross-check them against PyPI after upload.

---

## Step 6 — Run twine check

```bash
python -m twine check dist/*
```

Expected output:

```
Checking dist/cfdlab-<version>-py3-none-any.whl: PASSED
Checking dist/cfdlab-<version>.tar.gz: PASSED
```

Do not proceed if either check fails.

---

## Step 7 — Upload to TestPyPI

```bash
python -m twine upload --repository testpypi dist/*
```

Credentials: username `__token__`, password is your TestPyPI API token.

Verify the upload is live:

```bash
curl -s https://test.pypi.org/pypi/cfdlab/json | python -m json.tool | grep '"version"'
```

---

## Step 8 — Fresh install verification from TestPyPI

Create a clean virtual environment and install from TestPyPI:

```bash
python3 -m venv /tmp/verify-cfdlab
/tmp/verify-cfdlab/bin/pip install \
    --index-url https://test.pypi.org/simple/ \
    --extra-index-url https://pypi.org/simple/ \
    cfdlab==<version>
```

Verify the CLI entry point:

```bash
/tmp/verify-cfdlab/bin/cfdlab-orchestrator --help
```

Verify end-to-end with the demo project:

```bash
cd examples/orchestrator
/tmp/verify-cfdlab/bin/cfdlab-orchestrator project.toml --doctor
```

Expected output:

```
[cad]   cad_backend  -> echo (ok: /usr/bin/echo)
[mesh]  mesh_backend -> echo (ok: /usr/bin/echo)
...
```

Remove the test environment:

```bash
rm -rf /tmp/verify-cfdlab
```

---

## Step 9 — Upload to PyPI (production)

**This step is irreversible.** Once a version is published:
- It cannot be deleted (only yanked, which does not free the version number).
- It cannot be replaced or overwritten.
- If something is wrong, you must publish a new version (e.g. `<version>.post1` or bump the patch).

Confirm the SHA-256 digests in `dist/` match what you recorded in step 5.
If they do not match, stop and investigate.

```bash
sha256sum dist/*    # verify against step 5 values
python -m twine upload dist/*
```

Credentials: username `__token__`, password is your **PyPI** (not TestPyPI) API token.

---

## Step 10 — Verify on PyPI

```bash
curl -s https://pypi.org/pypi/cfdlab/json | python -m json.tool | grep '"version"'
```

Cross-check the SHA-256 digests from PyPI against step 5:

```bash
python -c "
import json, urllib.request
d = json.loads(urllib.request.urlopen('https://pypi.org/pypi/cfdlab/json').read())
for f in d['releases']['<version>']:
    print(f['filename'], f['digests']['sha256'][:16])
"
```

---

## Step 11 — Create GitHub Release

Go to https://github.com/TranTrongNghiaNguyen/CFDLab/releases/new

1. Select tag `v<version>` (already pushed in step 4)
2. Set title: `v<version>`
3. Paste the relevant section from `CHANGELOG.md` as the release notes
4. Optionally attach `dist/cfdlab-<version>.tar.gz` and `dist/cfdlab-<version>-py3-none-any.whl`
5. Publish the release

---

## Step 12 — Delete the release branch

Confirm the branch is fully merged:

```bash
git branch --merged master | grep release/<version>
git log --oneline master..release/<version>    # must be empty
```

Delete:

```bash
git branch -d release/<version>
git push origin --delete release/<version>
```

---

## Versioning policy

CFDLab uses [Semantic Versioning](https://semver.org):

| Change | Version bump |
|---|---|
| Bug fix, no new features | `PATCH`: `1.2.0` → `1.2.1` |
| New feature, backward-compatible | `MINOR`: `1.2.0` → `1.3.0` |
| Breaking change | `MAJOR`: `1.2.0` → `2.0.0` |

Version numbers are set in exactly two places and must always agree:
- `pyproject.toml` — `version = "x.y.z"`
- `CHANGELOG.md` — `# vx.y.z`

README.md and this guide also reference the version number in prose but are
not machine-readable sources of truth.

---

## Hotfix process

For a critical bug in a published release:

1. Branch from the tag: `git checkout -b hotfix/v<version>.1 v<version>`
2. Apply the fix
3. Bump the version to `<version>.1` in `pyproject.toml` and `CHANGELOG.md`
4. Push and open a pull request (this also creates a CI run)
5. Follow the full release process above
6. Merge the hotfix back to master and any active feature branches

Do not cherry-pick onto master and tag without going through the CI + TestPyPI
verification steps.

---

## What CI checks

The CI workflow (`.github/workflows/ci.yml`) runs five jobs:

| Job | What it checks |
|---|---|
| tests (3.12) | `pytest tests/` with stdlib Python 3.12 |
| tests (3.13) | Same with Python 3.13 |
| lint | `ruff check` + `mypy` with pinned versions |
| orchestrator-install | Fresh `pip install cfdlab` (no extras), `cfdlab-orchestrator --help` |
| dist | `python -m build` + `twine check` |

All five must be green before merging to master.
