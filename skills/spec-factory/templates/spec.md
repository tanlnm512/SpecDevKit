# Spec: <name>

**Status**: draft
**Type**: feature
**Tier**: full
**Risk**: medium
**Surfaces**: api
**Checks**: `<repo check command>`
<!-- Parser-exact headers per contracts/run.md:
     Status:   draft | approved | done
     Type:     feature | bugfix | hotfix | refactor | upgrade
     Tier:     tiny | full
     Risk:     low | medium | high  (absent reads medium; high runs all 4 reviewers)
     Surfaces: optional — `none`, or a comma- or space-separated subset of:
               ui, cli, api, auth, data, deps, secrets, crypto
               (omit the line when no surface applies)
     Checks:   backticked repo verification command run from repo root,
               or `none — reason` (turns the checks gate SKIPPED until ruled) -->

## What
<One paragraph describing the capability in user-visible terms. No file
paths, no internal symbols.>

## Why
<The problem or opportunity — what breaks or is missed without this.>

## Requirements
<!-- EARS-shaped SHALL statements (ubiquitous, WHEN, IF ... THEN, WHERE).
     Unique FR-### IDs; every requirement is testable and cited by at least
     one task and proved by at least one TC. -->
- **FR-001**: The system shall <standing capability>.

## Quality attributes
<!-- Applicable NFR-### constraints across security, privacy, performance,
     reliability, observability, and accessibility. Unique NFR-### IDs;
     each applicable NFR is testable and traced to a task and TC. -->
- **NFR-001**: The system shall <applicable quality constraint>.

## Scope
- **In**: <What this contract delivers.>
- **Out**: <Explicit non-goals deferred out of this change.>

## Assumptions & risks
- Assumption: <Named assumption and what invalidates it.>
- Risk: <Failure mode or dependency risk> — mitigation: <mitigation>.
