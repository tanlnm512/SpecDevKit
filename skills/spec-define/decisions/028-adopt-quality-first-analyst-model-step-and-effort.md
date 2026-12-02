# D-028 — assign the analyst brief to `model: inherit` and `effort: high`, with `intent` at `medium`

- **Context**: `agents/analyst.md` carried `model: sonnet` with no
  `effort:` line (from spec-design D-012). Spec-design D-098 gave the
  `intent` node a `medium` reasoning-effort override in
  `graph.MODEL_STEPS`, and spec-design D-100 sets every brief in the
  kit to its quality-first model step and reasoning effort.
- **Decision**: adopt spec-design D-100. `agents/analyst.md` moves from
  `model: sonnet` to `model: inherit` and adds `effort: high`, staying
  byte-identical to `skills/spec-design/agents/analyst.md`. Because
  `graph.MODEL_STEPS["intent"]` overrides reasoning effort to `medium`,
  every emitted `intent` payload carries `- Model step: standard` and
  `- Reasoning effort: medium` (and records those values on its `wave`
  and `digest` ledger rows per D-027).
- **Consequences**: intent grounding runs on the session's standard
  model at medium reasoning effort instead of an economy tier, while
  the shared analyst brief stays byte-identical across `spec-define`
  and `spec-design`. Cost if wrong: slightly higher baseline cost per
  intent spawn when the session model is more expensive than `sonnet`;
  pinned by `skills/spec-define/tests/test_intent_flow.py`
  `test_span_intent_emits_the_scout_payload_with_the_intent_lens` and
  `tools/tests/test_parity.py`.
