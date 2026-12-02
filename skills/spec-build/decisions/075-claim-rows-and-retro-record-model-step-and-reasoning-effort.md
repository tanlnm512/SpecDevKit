# D-075: claim rows record model step and reasoning effort from the wave row, and retro surfaces them

D-055 recorded the developer brief's `model:` line on every `claim` row
and folded `digest` rows into `retro.md`'s provenance table, leaving a
round-4 model step invisible in the ledger except through the `fail`
rows that preceded it. Spec-design D-098 put `- Model step:` and
`- Reasoning effort:` on every emitted payload, and spec-design D-099
added `model_step` and `reasoning_effort` to `LEDGER_FIELDS`, `wave`
rows, and the sweep's `digest` rows.

**Decision** (adopts spec-design D-099; amends D-055 decisions 1, 2,
and 7 — the ledger module and `graph.py` are replicated from
`spec-design` via `tools/parity.py`; this skill's half is `mark.py
claim` and `retro.py`):

1. **Ledger fields and row order.** `runs/ledger.jsonl` carries
   `model_step` and `reasoning_effort` immediately after `model`, per
   spec-design D-099. The provenance line grammar (D-055 decision 4,
   D-056) is unchanged, and D-074's ledger chain is unaffected because
   `row_hash` hashes whatever keys a row holds.
2. **`claim` reads `model_step` and `reasoning_effort` from the wave
   row for that payload file.** Inside its lock hold, `mark.py claim`
   looks up the latest `wave` row whose `stem`, `payload` sha256-12,
   and `wave` match the claimed `implementer-T###.md` file and copies
   its `model_step` and `reasoning_effort` onto the `claim` row (so a
   round-4 claim records `model_step: "step-up"` and
   `reasoning_effort: "high"` alongside the brief's own `model`). When
   no matching `wave` row carries them (e.g. a direct claim without an
   emit or a legacy wave row), `claim` falls back to the developer
   brief's frontmatter defaults (`brief_model_step` / `brief_effort`).
   `land`, `fail`, `release`, and `drop` rows remain unchanged.
3. **`retro.py` surfaces both columns.** `provenance_lines` adds
   `Model step` and `Reasoning effort` immediately after `Model` in the
   provenance table (reading `model_step` and `reasoning_effort` from
   each `digest` row, rendering `-` for legacy rows that omit them),
   with a 13-column separator matching the 13 headers.

**Consequences**: `claim` rows (the spawn-budget rows) and archived
`retro.md` tables record the requested step and reasoning effort,
including round-4 step-up spawns, without changing the provenance line
or invalidating pre-existing digest files. The cost if wrong: `claim`
still records the request, not the model a harness resolved; a payload
file altered on disk after emit no longer matches its `wave` row's sha
and falls back to the brief default instead of guessing. Pinned by
`skills/spec-build/tests/test_mark.py` `RunLedgerTests` and
`skills/spec-build/tests/test_execute_gates.py`
`Gate009HeadlessExecuteTests::test_the_round_that_steps_the_model_needs_a_runner_naming_it`
and `Gate011RunLedgerTests`.
