# D-009 — Assign the release manager to `step-up / high` and carry the header pair in the payload contract

**Status**: accepted (2026-12-02)

## Context

`agents/release-manager.md` carried `model: inherit` with no
`model-step:` or `effort:` line, and `spec-release` ships no payload
builder script: `contracts/run.md` and `agents/release-manager.md`
`## Inputs (the payload)` define the inputs the session passes once per
release. Spec-design D-097, D-098, and D-100 standardize the brief
grammar and the universal `- Model step:` / `- Reasoning effort:`
payload header pair across the kit.

## Decision

Adopt spec-design D-100:

1. **`agents/release-manager.md` keeps `model: inherit` and adds
   `model-step: step-up` and `effort: high`.** Release-notes editing
   reads untrusted commit/spec text and carries user-facing breaking
   and upgrade statements, so it runs at `step-up / high`.
2. **Both contract surfaces list the header pair first.**
   `contracts/run.md` § The release manager and
   `agents/release-manager.md` `## Inputs (the payload)` place
   `- Model step: step-up` and `- Reasoning effort: high` as the first
   input ahead of the collect JSON (`facts`).
3. **Staled eval results removed per spec-design D-067.** Updating the
   brief and contract changes this skill's surface hash and stales
   `evals/results/2026-11-27-r1.md` through `-r4.md`; all four are
   deleted rather than restamped.

## Consequences

The release manager's frontmatter, brief inputs section, and run
contract all agree on `step-up / high`, so harnesses with def-level
translation (`omp` → `@slow` + `thinking-level: high`, Claude Code →
`effort: high`) and harnesses that read the payload pair see the same
demand. Cost if wrong: because `spec-release` ships no payload builder,
the contract is session-followed prose rather than enforced code, and
`r1`–`r4` read `none` until live re-runs are recorded. Pinned by
`skills/spec-release/tests/test_release.py`
`ReleaseManagerPayloadContractTests::test_release_manager_brief_and_payload_pair_are_pinned`.
