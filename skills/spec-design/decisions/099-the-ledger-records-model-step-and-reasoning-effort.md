# D-099: the run ledger records requested model step and reasoning effort on wave, claim, and digest rows

D-075 recorded the brief's frontmatter `model:` value on every `wave`
row and copied it onto `digest` rows through the sweep, and D-098 added
`- Model step:` and `- Reasoning effort:` to every spawn payload from
one source (`payload_step_effort`). Nothing in the run ledger carried
either requested value: a per-node effort override (such as `intent` or
`constitution` at `medium`) or a round-4 `step-up` spawn left no trace
in `runs/ledger.jsonl` beyond the brief's own `model:` line and
preceding `fail` rows.

**Decision** (canonical for the ledger module and `graph.py`; amends
D-075 decisions 1 and 2; adopted in spec-build D-075 and spec-define
D-027):

1. **Two new `LEDGER_FIELDS` right after `model`.** `LEDGER_FIELDS` in
   `scripts/specstate.py` adds `model_step` (`economy` | `standard` |
   `step-up`) and `reasoning_effort` (`low` | `medium` | `high`)
   immediately after `model`, in that order. The field name
   `reasoning_effort` (never bare `effort`) keeps the ledger unambiguous
   against the contract's `**Effort**` agent-count tier (D-070). Both
   fields record the request, never the model a harness resolved.
2. **Written on `wave` rows from `payload_step_effort`.** `graph.py`
   `write_wave_payloads` writes `model_step` and `reasoning_effort` on
   every `wave` row using the same `payload_step_effort(item)` pair it
   wrote into the payload header (D-098). `model` stays the brief's own
   frontmatter `model:` line (never `<model>+1`). `run_start` and
   `run_end` rows stay unchanged.
3. **Propagated through the provenance sweep's `facts`.** `_sweep_digest`
   in `scripts/specstate.py` copies `model_step` and `reasoning_effort`
   from the matching `wave` row onto `digest`, `digest_malformed`, and
   `capability_missing` rows (omitted when the wave row carries none).
4. **The provenance line stays closed and unchanged.** `PROVENANCE_FIELDS`
   (D-075 decision 3, plus optional `tools-reported` per D-076 decision 4)
   is NOT extended: adding fields there would re-render pre-existing
   digest lines with `none` and make every prior digest read as
   unverified. The row chain (D-093) is unaffected because `row_hash`
   hashes whatever keys a row carries.

**Consequences**: every `wave`, `claim` (spec-build D-075), and joined
`digest` row records the requested model step and reasoning effort, and
replicated copies reach `spec-define` and `spec-build` via
`tools/parity.py`. The cost if wrong: `model_step` and
`reasoning_effort` still record the request rather than the model a
harness resolved (the answered-model question stays open for a future
scorecard); an unjoined digest or a legacy wave row predating this
decision omits both fields instead of guessing them. Pinned by
`skills/spec-design/tests/test_graph.py`
`RunLedgerTests::test_emit_writes_one_wave_row_per_payload_with_the_requests_facts`,
`::test_the_sweep_joins_a_digest_to_the_wave_row_of_its_payload`, and
`::test_the_sweep_refuses_a_digest_whose_report_lacks_a_required_tool`.
