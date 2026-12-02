# D-098: every spawn payload carries `- Model step:` and `- Reasoning effort:`, and `--runner` gains `{effort}`

D-068 and D-087 put a `- Model:` line in the execute payload's header on
fix round 4 alone, and gave `--runner` `{model}` (`<brief model>+1` on
that round). Every other spawn carried no model-step or reasoning-effort
signal in its payload: a session had to infer the step from the brief's
`model:` frontmatter alone, could not see per-node effort overrides
(such as `intent` and `constitution` running at `medium` effort on the
same `analyst.md` brief that `research` runs at `high`), and a
`--runner` template had no placeholder for reasoning effort.

**Decision** (canonical for the kit; extends D-068 and D-087, amends
neither):

1. **Universal payload pair.** `build_payload` in `graph.py` emits two
   `- ` header bullets on every spawn payload, right after `- skill_dir:`
   and before `TOOLS_ASK` (and before `- Model:` on round 4):
   - `- Model step: <economy|standard|step-up>`
   - `- Reasoning effort: <low|medium|high>`
   The bare `Effort:` head stays reserved for the contract's agent-count
   tier (D-070) and is never reused.
2. **Round 4 keeps its `- Model:` sentence verbatim.** `MODEL_STEP_LINE`
   (D-068, D-087) stays unchanged on fix round 4; its pair reads
   `step-up` / `high`.
3. **Value source: brief frontmatter with a per-node override table.**
   `specstate.brief_model_step` and `specstate.brief_effort` read the
   brief's own frontmatter (stdlib-only, no import of `tools/`, pinned
   by test to agree with `tools/brief_grammar.py` on every shipped
   brief). `graph.MODEL_STEPS`, beside `AGENT_BRIEFS`, declares per-node
   `(model_step, reasoning_effort)` overrides for every spawn node
   (`intent`, `research`, `constitution`, `tech`, `design`, `plan`,
   `qa`, `tasks`, `approve`, `execute`, `tick-commit`), where `None`
   inherits the brief's frontmatter (defaulting to `standard` / `high`).
   `intent` and `constitution` override reasoning effort to `medium`;
   round 4 of `execute` overrides to `("step-up", "high")`.
4. **`{effort}` in `--runner`.** `substitute()` gains `{effort}` beside
   `{model}` and `WrittenPayload` carries `effort`. `{model}` keeps
   `payload_model()` (`<brief model>[+1]`) unchanged.

**Consequences**:

- Every spawned payload across `spec-define`, `spec-design`, and
  `spec-build` (replicated via `tools/parity.py`) carries the same
  harness-neutral step/effort pair in one predictable header slot.
- Existing pins on `- Model:` (present on round 4 alone) and
  `PayloadHandshakeTests` (only `- ` bullets above `TOOLS_ASK`) stay
  green without weakening.
- `specstate.py` remains self-contained (no `tools/` import) while
  `tools/tests/test_brief_grammar.py` pins agreement with
  `tools/brief_grammar.py` across all shipped briefs.
