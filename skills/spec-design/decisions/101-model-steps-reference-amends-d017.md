# D-101: ship `references/model-steps.md` across all seven skills (amends D-017)

D-017 placed Factory Droid's model-tier mapping in
`references/droid-modes.md` and mapped `model:` frontmatter directly to
Task `complexity` (with the D-016 cheap tier mapping to `light`). The
spec-to-prod split emptied that `references/droid-modes.md` slot, and
D-097–D-100 replaced the single-key tiering model with the three-key
brief grammar (`model:`, `model-step: step-up`, `effort:`) and the
universal `- Model step:` / `- Reasoning effort:` payload header pair.
Each harness now needs one canonical reference stating how to apply that
pair, without leaking harness-specific prose into `SKILL.md`.

**Decision** (amends D-017's mapping sentence):

1. **One byte-identical reference in all seven skills.** Every skill
   ships `references/model-steps.md` (creating `references/` in
   `spec-build`, `spec-ship`, and `spec-release`), parity-pinned by
   `tools/tests/test_parity.py` (`ModelStepsParityTests`). It states the
   brief grammar, the payload header pair, per-harness handling (Factory
   Droid `complexity` rules, omp `@smol`/`@slow`/`thinking-level`,
   Claude Code, byte-copy/agy, OpenCode/Kilo/ZCode/Codex/Gemini), inline
   sessions, and the fix-round rule.
2. **Droid `complexity` mapping (amends D-017).** Task `complexity` now
   maps from the payload header pair rather than `model:` alone:
   `Model step: step-up` → `complexity: heavy`; otherwise
   `Reasoning effort: high` or `medium` → `complexity: medium`, and
   `low` → `complexity: light`. Pass `complexity` explicitly on every
   Task call, use `explorer` with an explicit tier for read-only roles,
   and never configure `medium` as a GLM reasoning effort value.
3. **Harness-neutral `SKILL.md` pointer.** Each of the seven `SKILL.md`
   files carries one harness-neutral pointer sentence naming
   `references/model-steps.md` (with no `D-###` citation).
4. **Update `HARNESS-FACTS.md`.** The two Droid rows that still named
   `references/droid-modes.md` now point to `references/model-steps.md`.

**Consequences**: every installable skill is self-contained for
model-step and reasoning-effort dispatch, `SKILL.md` stays
harness-neutral, and `ModelStepsParityTests` prevents the seven copies
from drifting. The cost if wrong: editing one copy without updating the
other six fails `tools/tests/test_parity.py`.
