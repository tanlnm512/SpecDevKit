# D-080: fix rounds 2–3 keep round 1's model step across a continue or a re-spawn

**Context**. D-051, D-052, and spec-design D-068 placed the one-step-up
escalation on fix round 4 alone (`MODEL_STEP_ROUND = 4`), while
`SKILL.md` § Fix rounds allowed rounds 2–3 to continue the same
developer or launch a fresh spawn without stating which model step a
fresh spawn takes. A session that re-spawned round 2 or 3 on a stronger
model spent round 4's escalation early and blurred the round ladder; a
session that stepped down undermined the brief's baseline assignment
(D-076).

**Decision** (clarifies D-051 and D-052; no engine change):

1. **The step is the round's, not the spawn's.** In
   `skills/spec-build/SKILL.md` § Fix rounds, rounds 1–3 run on the
   brief's model and rounds 2–3 keep round 1's model step whether the
   developer is continued or re-spawned fresh: a re-spawn takes the
   brief's own `model:` line, never a step-up and never a step-down;
   the step-up is round 4's alone.
2. **Stated deviation in `contracts/execution.md` § Fix rounds.** A
   session that re-spawns rounds 2–3 on a step-up has spent round 4's
   escalation early — it states so in the run output, and round 4 still
   goes one model step above the brief.
3. **Glossary clause (`GLOSSARY.md`).** The `model step` row records
   that fix rounds 2–3 keep round 1's step (the brief's own `model:`
   line) whether continued or re-spawned fresh, never a step-up and
   never a step-down, and points at `contracts/execution.md` § Fix
   rounds alongside `SKILL.md` § Fix rounds and D-080.
4. **No engine or budget-file change.** `graph.py` already emits
   `- Model step: standard` on rounds 1–3 and `- Model step: step-up`
   with `MODEL_STEP_LINE` on round 4 alone; `rules/agent-limits.md` is
   unchanged (it already states that rounds 1–3 run on the brief's
   model and round 4 steps up).

**Consequences**. The fix-round ladder means the same thing on every
continue or re-spawn path, matching `references/model-steps.md`
§ Fix-round rule. The cost if wrong: an under-powered round-1 spawn
stays at the brief's step until round 4 — acceptable now that D-076
starts `spec-developer` at `standard` / `high` from round 1 and the
same-signature rule (D-044, D-066) catches repeated failures before
round 4. Pinned by `skills/spec-build/tests/test_execute_gates.py`
(`Gate006WaveAndFixRoundTests::test_an_open_fix_round_reopens_a_landed_task_with_its_evidence`),
`skills/spec-build/tests/test_mark.py`, and `tools/drift-check.py`.
