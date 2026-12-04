# Spec: <name>

**Status**: draft
**Type**: feature
**Tier**: tiny
**Risk**: low
**Surfaces**: cli
**Checks**: `<repo check command>`
<!-- Parser-exact headers per contracts/run.md:
     Status:   draft | approved | done
     Type:     feature | bugfix | hotfix | refactor | upgrade
     Tier:     tiny  (one-file contract: no tech.md, tasks.md, or tests.md;
                      this file is the status holder)
     Risk:     low | medium | high  (absent reads medium; high runs all 4 reviewers)
     Surfaces: optional — `none`, or a comma- or space-separated subset of:
               ui, cli, api, auth, data, deps, secrets, crypto
               (omit the line when no surface applies)
     Checks:   backticked repo verification command run from repo root,
               or `none — reason`
     At the commit gate, the session adds the delivery line to this header
     block: **Delivered**: commit @ sha (or commit @ - without git). -->

## What
<One paragraph describing the change in user-visible terms. No file paths,
no internal symbols.>

## Why
<The problem or opportunity this small change addresses.>

## Requirements
- **FR-001**: The system shall <observable requirement>.

## Tasks
<!-- Status holder at tiny tier (burndown-free). IDs are assigned once and
     never renumbered; strike dropped tasks with their D-### decision. Only
     scripts/factory.py writes (in-progress), (implemented), (blocked),
     (fix n/3), and (fixed n/3). Only the session writes [x] at commit. -->
<!-- Example task entry:
- [ ] T001 Add CLI flag for dry-run output (FR-001) (after T000)
  Touches: `src/cli/main.py`, `tests/test_cli.py`
  Proves: TC-001
-->
- [ ] T001 <verb phrase> (FR-001)
  Touches: `<path>`
  Proves: TC-001

## Tests
<!-- Optional at tiny tier. Business-language Given/When/Then — no file
     paths or internal symbols. Every TC has one owning task above. -->
<!-- Example test case entry:
### TC-001 — Dry-run prints planned changes without writing files
- **Proves**: FR-001
- **Given** a valid input directory **When** the user invokes the CLI with dry-run enabled **Then** the planned changes are printed and no files are modified
- **Proof**: `pytest tests/test_cli.py -k test_dry_run`
-->
### TC-001 — <case name>
- **Proves**: FR-001
- **Given** <initial state> **When** <user or system action> **Then** <observable outcome>
- **Proof**: `<command>`
