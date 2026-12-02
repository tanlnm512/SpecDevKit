# D-035: assign every spec-review brief to its quality-first model step and reasoning effort

D-032 placed the universal `- Model step:` and `- Reasoning effort:`
pair on lines 2–3 of every rendered oracle ask (`ASK_STEPS` and
`REVIEW_LENS_STEPS`), while every brief under `agents/spec-review-*.md`
still read `model: inherit` with no `model-step:` or `effort:` line.
Spec-design D-097 established the allow-listed brief grammar and
spec-design D-100 lands the quality-first assignment across every kit
brief so installed agent definitions agree with the asks.

**Decision** (adopts spec-design D-100; complements D-032):

1. **Brief frontmatter across all seven `agents/spec-review-*.md`
   files:**
   - `spec-review-scout.md`: `model: sonnet` (was `inherit`),
     `effort: medium` — the kit's one economy-step brief.
   - `spec-review-correctness.md` and `spec-review-security.md`:
     `model: inherit`, `model-step: step-up`, `effort: high`.
   - `spec-review-quality.md`, `spec-review-fixer.md`,
     `spec-review-confirmer.md`, and `spec-review-verifier.md`:
     `model: inherit`, `effort: high`.
2. **Per-ask exceptions stay on the oracle ask lines (D-032).**
   `spec-review-quality` serves multiple stages: its quality lens runs
   at its brief's `standard / high`, while `triage`, `final`, and
   `loop-final` step up to `step-up / high` and `cross-lens` runs at
   `standard / medium`; fast-mode `general` and `fix-review` carry
   `step-up / high` on lines 2–3 of their asks.
3. **Brief bodies and tool boundaries are untouched.** Only frontmatter
   lines change: `systems.confirm` and `systems.verify` remain
   byte-verbatim copies of their brief bodies (D-027), and every reader
   still grants files only with `Bash`, `Write`, and `Edit` disallowed
   (D-028).

**Consequences**: installed defs on harnesses that read frontmatter
(`omp`, Claude Code) match the oracle's quality-first assignments for
every single-stage role, while multi-stage overrides ride the ask lines
D-032 already renders. The cost if wrong: running `spec-review-scout`
on an economy tier risks a shallower codebase map on an unusually
tangled repo (mitigated because reviewers still read the full diff and
evidence their own findings), and harnesses that cannot act on
`model-step: step-up` in a def still depend on the session honouring
lines 2–3 of the ask. Pinned by
`skills/spec-review/tests/test_review_orchestrator.py`
`JudgeBriefTests::test_reader_briefs_grant_files_only`,
`AskRenderingTests`, and `tools/tests/test_omp_defs.py`
`ModelTierTests`.
