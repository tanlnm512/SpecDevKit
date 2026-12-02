# D-100: assign every kit brief to its quality-first model step and reasoning effort

D-012 and D-016 put `spec-analyst` and `spec-developer` on `model: sonnet`
while leaving every other brief on `model: inherit` with no `effort:`
line. D-097 established the three-key brief grammar (`model:`,
`model-step: step-up`, `effort:`), D-098 put the universal
`- Model step:` / `- Reasoning effort:` header pair on every `graph.py`
payload, D-099 recorded both on the run ledger, and `spec-review` D-032
put the same pair on every review ask. Until the briefs themselves carry
the quality-first assignment, `omp-defs.py` still renders `analyst` and
`developer` to `@smol`, no brief renders `@slow` or `thinking-level:`,
and the non-builder contracts (`spec-ship`, `spec-release`,
`spec-discover`) carry no payload pair.

**Decision** (canonical for the kit; supersedes D-012 and D-016's
cheap-tier assignments; adopted in `spec-build` D-076, `spec-define`
D-028, `spec-discover` D-014, `spec-review` D-035, `spec-ship` D-011,
and `spec-release` D-009):

1. **Quality-first brief frontmatter across all 17 shipped briefs.**
   Every brief states `model:` and `effort:`, and step-up briefs add
   `model-step: step-up` beside `model: inherit`:

   | Brief (copies) | `model` | `model-step` | `effort` | Payload-level exceptions |
   |---|---|---|---|---|
   | `spec-analyst` (`spec-define`, `spec-design`) | `inherit` (was `sonnet`) | — | `high` | `intent` and `constitution` → `medium` (`graph.MODEL_STEPS`, D-098) |
   | `spec-architect` (`spec-design`) | `inherit` | — | `high` | none |
   | `spec-tester` (`spec-design`) | `inherit` | — | `high` | none |
   | `spec-auditor` (`spec-design`, `spec-build`) | `inherit` | `step-up` | `high` | none (contract and implementation-diff both `step-up` / `high`) |
   | `spec-developer` (`spec-build`) | `inherit` (was `sonnet`) | — | `high` | fix round 4 → `step-up` / `high` (`model_step(item)`, D-068/D-098) |
   | `spec-panelist` (`spec-discover`) | `inherit` | — | `high` | none (three lenses; `contracts/run.md` item 1) |
   | `spec-review-scout` (`spec-review`) | `sonnet` (was `inherit`) | — | `medium` | none |
   | `spec-review-correctness` (`spec-review`) | `inherit` | `step-up` | `high` | fast-mode `general` and `fix-review` carry `step-up` / `high` on the ask line (D-032) |
   | `spec-review-security` (`spec-review`) | `inherit` | `step-up` | `high` | none |
   | `spec-review-quality` (`spec-review`) | `inherit` | — | `high` | `triage`, `final`, `loop-final` → `step-up` / `high`; `cross-lens` → `standard` / `medium` (D-032) |
   | `spec-review-fixer` (`spec-review`) | `inherit` | — | `high` | none |
   | `spec-review-confirmer` (`spec-review`) | `inherit` | — | `high` | none |
   | `spec-review-verifier` (`spec-review`) | `inherit` | — | `high` | none |
   | `spec-integrator` (`spec-ship`) | `inherit` | — | `high` | `pr-text` → `standard` / `medium`; `threads` → `step-up` / `high` (`contracts/run.md`) |
   | `spec-release-manager` (`spec-release`) | `inherit` | `step-up` | `high` | none (`contracts/run.md` + brief `## Inputs`) |

2. **Shared twins stay byte-identical and root personas regenerate from
   source.** Both copies of `analyst.md` (`spec-define`, `spec-design`)
   and `auditor.md` (`spec-design`, `spec-build`) update together.
   Root `agents/*.md` views are regenerated via
   `tools/agent-defs.py --target agy`, never hand-edited.
3. **Non-builder contracts carry the universal payload pair.**
   `spec-ship/contracts/run.md`, `spec-release/contracts/run.md` (with
   `agents/release-manager.md` `## Inputs`), and
   `spec-discover/contracts/run.md` state `- Model step:` and
   `- Reasoning effort:` at the head of their payload lists, each pinned
   by its skill's test suite.
4. **Staled eval results are removed, not restamped (D-067).** Editing
   briefs hashes into `SURFACE_PARTS` and stales the seven stamped
   results (`spec-build` `2026-11-27-e7..e9.md` and `spec-release`
   `2026-11-27-r1..r4.md`), which are deleted rather than edited.

**Consequences**: every role in the kit now declares its model step and
reasoning effort once in its brief frontmatter, with per-node, per-ask,
and per-mode exceptions carried explicitly on the payload header. Under
`omp-defs.py`, `spec-review-scout` alone renders `model: "@smol"` with
`thinking-level: medium`, the four step-up roles render `model: "@slow"`
with `thinking-level: high`, and every other role inherits the session
model with `thinking-level: high`. The cost if wrong: promoting
`analyst` and `developer` off `sonnet` raises baseline token cost on
sessions where `sonnet` is cheaper than the session model, and a user
who wants an economy tier restores `model: sonnet` on a brief and
re-syncs; the seven removed eval results leave those cases unrecorded
until live re-runs land. Pinned by `tools/tests/test_omp_defs.py`
`ModelTierTests`, `tools/tests/test_agent_defs.py`,
`tools/tests/test_brief_grammar.py`, `tools/tests/test_parity.py`, and
`skills/spec-design/tests/test_graph.py` `PayloadModelStepEffortTests`.
