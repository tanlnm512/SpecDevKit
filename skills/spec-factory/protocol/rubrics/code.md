# Code review rubric (`CODE-01` .. `CODE-12`)

Lens: `code`. Cite the exact rule id (`CODE-01` .. `CODE-12`) in every
finding line and quote the deciding lines under `## Evidence`.

## CODE-01 — Contract and requirement fidelity
- **Trace**: Compare changed behavior, outputs, exit codes, and side
  effects against every FR and applicable NFR in `spec.md` and the
  design decisions in `tech.md`.
- **Demonstrate**: Quote the contract clause and the implementing lines
  showing a missing requirement, contradicted behavior, or wrong edge
  semantics.
- **Out of scope**: Unstated enhancements or alternative designs that
  still satisfy every FR/NFR.

## CODE-02 — Logic errors and edge cases
- **Trace**: Follow conditionals, loop bounds, null/empty/zero inputs,
  sorting/ordering, arithmetic, and state transitions through the diff.
- **Demonstrate**: Name the concrete input or state that triggers the
  wrong branch, off-by-one, or incorrect result, quoting the deciding
  lines.
- **Out of scope**: Impossible states ruled out by types or verified
  callers.

## CODE-03 — Error handling and failure paths
- **Trace**: Follow exceptions, error returns, I/O failures, partial
  writes, and timeouts from where they can fail to how callers observe
  them.
- **Demonstrate**: Show a swallowed exception, false-success return,
  corrupted partial state, or leaked resource on a reachable failure
  path.
- **Out of scope**: Catching unrecoverable runtime fatal errors or
  redundant checks for invariants already guaranteed at the boundary.

## CODE-04 — State, concurrency, and resource lifecycle
- **Trace**: Inspect shared mutable state, async/concurrent execution,
  locks, file handles, connections, timers, and listeners touched by
  the diff.
- **Demonstrate**: Show a concrete race, re-entrancy hazard, deadlock
  ordering, or unclosed handle on a normal or error exit path.
- **Out of scope**: Purely synchronous, single-owner local state with
  no concurrent entry point.

## CODE-05 — API and caller compatibility
- **Trace**: For every changed function signature, return shape, CLI
  flag, config key, or wire schema, grep the repo for all callers and
  consumers.
- **Demonstrate**: Quote the changed definition alongside an un-updated
  in-repo caller or an un-deprecated breaking change to an external
  interface.
- **Out of scope**: Internal refactors where every caller was updated
  atomically in the same diff.

## CODE-06 — Data integrity and persistence
- **Trace**: Follow writes to disk, databases, ledgers, locks, and
  caches, plus serialization/deserialization round-trips.
- **Demonstrate**: Show silent truncation, lossy round-trip, non-atomic
  write leaving corrupt files on interruption, or stale cached/indexed
  state after mutation.
- **Out of scope**: Ephemeral in-memory data with no durability
  expectation.

## CODE-07 — Scope discipline and over-build
- **Trace**: Compare every modified/added file and hunk against the
  contract's `Tasks` (`Touches:`) and FR/NFR list.
- **Demonstrate**: Point to unrequested behavior changes, speculative
  abstractions with no caller, or edits to unrelated code outside the
  approved contract.
- **Out of scope**: Tests proving the contract and user-facing docs
  directly invalidated by the change.

## CODE-08 — Duplication and broken reuse
- **Trace**: Grep the changed area for existing helpers, constants, or
  parsers doing the same job as newly added code.
- **Demonstrate**: Cite both the new code and the existing canonical
  implementation showing a third copy of non-trivial logic or silent
  divergence between copies.
- **Out of scope**: Two short independent snippets where forcing reuse
  would introduce fragile coupling.

## CODE-09 — Test validity and regression coverage
- **Trace**: Read every new or modified test alongside the code it
  exercises and the spec's `**Type**` (`bugfix`/`hotfix`/`refactor`).
- **Demonstrate**: Show a tautological test (recomputing expected
  output with production logic), a test that mocks away the behavior it
  claims to prove, a test with no observable assertion, or a bugfix
  test that would pass even before the fix.
- **Out of scope**: Skipping tests on pure renames, docs, or config, or
  omitting exhaustive combinatorial matrices.

## CODE-10 — Process debris and dead code
- **Trace**: Scan every added hunk and untracked file for leftover
  debug prints, temporary files, commented-out code blocks, unreachable
  branches, or TODOs about the current task.
- **Demonstrate**: Quote the exact leftover lines and their location.
- **Out of scope**: Structured logging explicitly required by an FR/NFR
  or pre-existing comments outside changed hunks.

## CODE-11 — Performance regressions on unbounded paths
- **Trace**: Inspect loops, repeated I/O or queries, and allocations
  operating on collections or inputs that can grow with repo, user, or
  dataset size.
- **Demonstrate**: Show the quadratic scan, N+1 query/read loop, or
  unbounded in-memory load and the growing input that drives it.
- **Out of scope**: Micro-optimizations on small, fixed-bound inputs.

## CODE-12 — Repo rules and engineering conventions
- **Trace**: Check the diff against root `AGENTS.md` / `CLAUDE.md`
  constraints (e.g. stdlib-only dependencies, generated-surface rules,
  commenting or architectural boundaries).
- **Demonstrate**: Quote both the violated repo rule and the offending
  lines in the diff.
- **Out of scope**: Formatting, import order, or lint checks already
  enforced by the repo's check command.
