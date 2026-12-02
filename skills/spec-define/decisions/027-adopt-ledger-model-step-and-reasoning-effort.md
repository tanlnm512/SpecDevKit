# D-027 — the run ledger records requested model step and reasoning effort on wave and digest rows

- **Context**: spec-design D-099 adds `model_step` and
  `reasoning_effort` to the run ledger right after `model` so every
  emitted `wave` row and joined `digest` row records the requested
  model step and reasoning effort alongside the brief's `model:` line,
  without changing the closed provenance-line grammar.
- **Decision**: adopt spec-design D-099. `scripts/specstate.py` and
  `scripts/graph.py` are replicated from the `spec-design` master via
  `tools/parity.py`: every `intent` wave emitted by `graph.py` records
  `model_step` and `reasoning_effort` on its `wave` row, and the
  provenance sweep propagates both fields onto joined `digest`,
  `digest_malformed`, and `capability_missing` rows while leaving the
  appended `provenance:` line unchanged.
- **Consequences**: an intent run's requested model step and reasoning
  effort (including `intent`'s `medium` reasoning-effort override from
  spec-design D-098) are preserved in `runs/ledger.jsonl` past archive.
  Cost if wrong: both fields describe the request rather than the model
  a harness resolved, and pre-existing rows without them omit the
  fields rather than backfilling guesses; pinned through the shared
  master's `skills/spec-design/tests/test_graph.py` `RunLedgerTests`
  and `tools/parity.py --check`.
