# Intent: <name>

**Type**: feature
**Baseline**: <version @ sha>
**Created**: <YYYY-MM-DD>
<!-- Type: feature | bugfix | hotfix | refactor | upgrade (inherited by
     spec.md). Baseline: repo version @ HEAD sha when discover scouted the
     codebase (or none @ - without git). -->

The discover artifact — what the user wants and why, grounded in the repo,
before any contract file is authored.

## Problem
<The problem or opportunity in the user's words — what hurts, for whom,
and the cost of the status quo.>

## Audience
<Who this serves and what each situation needs from the change.>

## Constraints
<Hard bounds verified from the repo first — stack, compatibility, scale,
policy, or deadline. Every unverified bound belongs under Assumptions.>

## Questions
<!-- During discover, open frontier questions are recorded here using the
     open-question marker from contracts/run.md and removed as each round
     closes. Every question closes in one of three states: answered (folded
     above), deferred (Scope out, with user assent), or assumed
     (Assumptions, with user assent). Keep closed questions listed below so
     spec authoring inherits the reasoning. -->
- Q1: <closed question> — answered: <resolution>

## Scope out
- <Explicit non-goal or question deferred with the user's assent and why.>

## Assumptions
- <Named assumption accepted by the user and what would invalidate it.>

## FR seeds
<!-- EARS-shaped seed requirements (one verb, one system, testable).
     spec.md grows these into the full FR and NFR set. -->
- **FR-001**: The system shall <standing capability>.
- **NFR seeds**: <Applicable quality bounds across security, privacy,
  performance, reliability, observability, and accessibility, or none with
  reason.>
