# D-076: assign developer to standard/high and auditor to step-up/high

Spec-design D-016 placed `spec-developer` on `model: sonnet` while
`spec-auditor` sat on `model: inherit` with no `model-step:` or
`effort:` lines. Spec-design D-097, D-098, and D-099 introduced the
allow-listed brief grammar, universal payload header pair, and ledger
recording; spec-design D-100 lands the quality-first assignment across
every brief in the kit.

**Decision** (adopts spec-design D-100; supersedes the cheap-tier
developer assignment from spec-design D-016):

1. **`agents/developer.md` moves to `model: inherit` and `effort: high`.**
   Execute rounds 1–3 now carry `- Model step: standard` and
   `- Reasoning effort: high` (`{model}` = `inherit`, ledger
   `model: "inherit"`, `model_step: "standard"`,
   `reasoning_effort: "high"`). Fix round 4 still escalates via
   `model_step(item)` to `- Model step: step-up` and
   `- Reasoning effort: high` (`{model}` = `inherit+1`) with
   `MODEL_STEP_LINE` unchanged.
2. **`agents/auditor.md` gains `model-step: step-up` and `effort: high`.**
   It keeps `model: inherit` and stays byte-identical to
   `skills/spec-design/agents/auditor.md`, so implementation-diff
   audits (`tick-commit`) carry `- Model step: step-up` and
   `- Reasoning effort: high`.
3. **Staled eval results removed per spec-design D-067.** Updating the
   briefs changes this skill's surface hash and stales
   `evals/results/2026-11-27-e7.md`, `-e8.md`, and `-e9.md`; all three
   are deleted rather than restamped.

**Consequences**: implementation tasks run on the session's standard
model at high reasoning effort from round 1 instead of spending early
rounds on an economy tier, and implementation-diff audits request a
step-up model explicitly. The cost if wrong: higher baseline cost on
routine tasks compared to `model: sonnet`, and `e7`–`e9` read `none`
until live re-runs are recorded. Pinned by
`skills/spec-build/tests/test_execute_gates.py`,
`skills/spec-build/tests/test_mark.py`,
`skills/spec-build/tests/test_claim_registry.py`,
`skills/spec-build/tests/test_run_budgets.py`, and
`tools/tests/test_parity.py`.
