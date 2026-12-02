# D-102: record `WAVE_WIDTH = 5` and `--wave-width N` in the shared engine

**Context**. `graph.py --run`'s print runner ended every wave with
`wave emitted — spawn these payloads in one message (…), then re-run`.
A wide frontier spawned every payload in one harness message, so a
provider rate limit failed the whole batch at once. `--parallel` could
not be reused because it batches the headless custom runner alone and
is gated differently.

**Decision** (canonical engine record for spec-build D-077):

1. **`WAVE_WIDTH = 5` in `skills/spec-design/scripts/specstate.py`.**
   Defined beside `BUDGET_SPAWNS` and `BUDGET_MINUTES` and replicated to
   `spec-build` and `spec-define` via `tools/parity.py`.
2. **`--wave-width N` on `skills/spec-design/scripts/graph.py`.**
   Requires `--run` (exit 2 without `--run`, including when given the
   default value) and refuses values below `0` (exit 2). `0` lifts the
   bound.
3. **Emit line states width and message count.** When `wave_width > 0`,
   the print runner computes `ceil(len(written) / wave_width)` and
   prints `wave emitted — spawn these payloads at most {K} per message
   ({n} message(s); {how}), then re-run after the last message`. When
   `wave_width == 0`, it prints `wave emitted — spawn these payloads in
   one message (1 message, width unbounded; {how}), then re-run`.
4. **Wave emission and budgets stay whole.** `write_wave_payloads`,
   `frontier_payloads`, `budget_stop`, and `budget_overrun` are
   unchanged: the engine emits the whole disjoint wave and checks
   budgets against the whole wave.

**Consequences**. Every skill in the parity closure shares one default
width and CLI flag without altering wave scheduling, claims, or run
budgets. The cost if wrong: chunking is advisory on the print runner's
emit line — a harness or session that ignores the line still spawns the
wave in one message, and `--wave-width 0` restores single-message
guidance explicitly. Pinned by `skills/spec-design/tests/test_graph.py`
(`Exec007MaxWavesTests::test_print_runner_stops_after_one_wave_naming_the_agent_types`
and `WaveWidthTests`) and `tools/tests/test_parity.py`.
