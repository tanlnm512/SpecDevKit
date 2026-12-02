# D-032: every rendered ask carries its model step and reasoning effort on lines 2–3

`review_orchestrator.py` renders every panel spawn's prompt through
`_render_ask` (`ask --kind K --ctx ...`, single and batch), while
`cmd_systems` supplies the role's system prompt once per run. Before
this decision, neither surface carried the spawn's requested model step
or reasoning effort: a brief's frontmatter could express only one tier
per archetype, which cannot separate the asks seated on the same brief
(`spec-review-quality` runs the quality lens at standard / high,
cross-lens deduplication at standard / medium, and per-lens triage,
final assessment and fix-loop final assessment at step-up / high;
fast-mode `general` review and `fix-review` ride a session-chosen lens
brief and both need step-up / high). Putting the pair into `O systems`
would break its closed key set, and editing the confirmer or verifier
brief bodies would disturb their byte-verbatim contract (D-027).

**Decision**:

1. **Universal payload pair on lines 2–3 of every rendered ask.**
   `_render_ask` places two harness-neutral header lines directly below
   `TOOLS_ASK` on every ask, in both single and batch mode:

   ```
   - Model step: <economy|standard|step-up>
   - Reasoning effort: <low|medium|high>
   ```

   `TOOLS_ASK` stays line 1 verbatim and appears exactly once (D-029).
   The effort line is labelled `Reasoning effort:`, never the bare
   `Effort:` taken by spec-design's agent-count tier. The model step is
   relative (`economy`, `standard`, `step-up`), never a provider model
   id (spec-design D-068 decision 4).

2. **One table per ask kind, and per review lens.** The values come
   from `ASK_STEPS` (closed over every key in `ASK_RENDERERS`) and
   `REVIEW_LENS_STEPS` (keyed by `ctx["lens"]["label"]` for `review`
   and `review-project`) in `scripts/review_orchestrator.py`, reflecting
   the quality-first assignment:

   | Ask kind (or review lens) | Model step | Reasoning effort |
   |---|---|---|
   | `scout` | `economy` | `medium` |
   | `review` / `review-project` · `correctness` | `step-up` | `high` |
   | `review` / `review-project` · `security` | `step-up` | `high` |
   | `review` / `review-project` · `quality` | `standard` | `high` |
   | `review` / `review-project` · `general` | `step-up` | `high` |
   | `triage` / `triage-project` | `step-up` | `high` |
   | `cross-lens` | `standard` | `medium` |
   | `confirm` / `confirm-project` | `standard` | `high` |
   | `final` / `final-project` | `step-up` | `high` |
   | `fixer` | `standard` | `high` |
   | `verify` | `standard` | `high` |
   | `fix-review` | `step-up` | `high` |
   | `loop-final` | `step-up` | `high` |

   A `review` or `review-project` context whose `lens` omits `label` or
   names a custom lens falls back to `ASK_STEPS[kind]` (`standard` /
   `high`) instead of failing or guessing `step-up`.

3. **Closed systems and verbatim brief bodies stay untouched.**
   `cmd_systems` gains no new key, and no brief body under `agents/` is
   edited by this decision; brief frontmatter lines are a separate
   assignment change.

**Consequences**: every ask the oracle produces now states its
per-ask and per-lens model step and reasoning effort in one uniform
place without adding a round trip or touching `O systems` or the
judge briefs. A session or harness that routes spawns per call reads
lines 2–3 directly; a harness that cannot express per-call routing
still sees the exact demand in the ask text. The cost if wrong: the
lines describe the request — nothing in the oracle verifies which model
or reasoning level answered, and a caller that constructs a `review`
ask without `lens.label` lands on `standard / high` rather than
stepping up. Pinned by
`AskRenderingTests::test_every_ask_carries_its_model_step_and_reasoning_effort_on_lines_2_and_3`,
`::test_ask_steps_table_covers_every_renderer_and_lens`, and the
unchanged `::test_every_ask_opens_with_the_tools_ask`,
`JudgeBriefTests::test_systems_keep_the_inline_roles`, and
`::test_systems_carry_each_brief_body_byte_verbatim`.
