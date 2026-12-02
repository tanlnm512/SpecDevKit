# D-011 — Assign the integrator brief to `effort: high` and carry per-mode model step and effort in the payload contract

**Status**: accepted (2026-12-02)

## Context

`agents/integrator.md` carried `model: inherit` with no `effort:` line,
and `spec-ship` ships no payload builder script: `contracts/run.md`
defines the integrator payload that the session composes for both modes
(`pr-text` and `threads`). Spec-design D-097, D-098, and D-100
standardize the brief grammar and the universal `- Model step:` /
`- Reasoning effort:` payload header pair across all seven skills.

## Decision

Adopt spec-design D-100:

1. **`agents/integrator.md` keeps `model: inherit` and adds
   `effort: high`.** The brief's default is standard / high, with no
   `model-step:` marker because the two modes have different demands.
2. **`contracts/run.md` § The integrator payload adds item 2 right
   after `Mode:` with the per-mode header pair:**
   - `pr-text` — `- Model step: standard` and
     `- Reasoning effort: medium` (tightening script-assembled PR text
     without altering facts).
   - `threads` — `- Model step: step-up` and
     `- Reasoning effort: high` (classifying untrusted reviewer threads
     and drafting replies).
3. **Pinned in the skill's test suite.**
   `tests/test_ship.py` `IntegratorPayloadContractTests` pins both the
   brief frontmatter and the per-mode header pair in `contracts/run.md`.

## Consequences

Both integrator modes state their model step and reasoning effort
explicitly in the one contract the session reads when composing a
payload, separating routine PR-body editing (`standard / medium`) from
judgment-heavy review-thread classification (`step-up / high`). Cost if
wrong: because `spec-ship` has no payload builder, the contract is
session-followed prose and nothing verifies at runtime that the session
included the lines or honoured the step-up on `threads`. Pinned by
`skills/spec-ship/tests/test_ship.py`
`IntegratorPayloadContractTests::test_integrator_brief_and_payload_pair_are_pinned`.
