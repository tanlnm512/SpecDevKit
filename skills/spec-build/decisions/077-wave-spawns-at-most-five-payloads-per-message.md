# D-077: a wave spawns at most five payloads per message

**Context**. The execute round in `SKILL.md` said "Spawn exactly the
emitted payloads in ONE message". A wide frontier put every developer
spawn into one harness message, so a provider rate limit failed several
spawns together — each read as a call that did not answer (D-049). The
only existing width control was `graph.py --parallel`, which batches
the headless custom runner alone and is refused outside `--run` with a
custom runner.

**Decision** (adopts spec-design D-102 — `specstate.py` and `graph.py`
are replicated from `spec-design` via `tools/parity.py`):

1. **`WAVE_WIDTH = 5` in `specstate.py`.** The default width bound lives
   beside `BUDGET_SPAWNS` and `BUDGET_MINUTES`, replicated across the
   parity closure. It is not added to `rules/agent-limits.md` because
   it is a spawn-message chunking bound rather than an engine-enforced
   developer brief limit.
2. **`graph.py --run --wave-width N` sets it per run; `0` lifts it.**
   Negative values and use without `--run` are refused (exit 2). The
   print runner's emit line states the active width and the message
   count (`at most {K} per message ({n} message(s); …), then re-run
   after the last message`), or `in one message (1 message, width
   unbounded; …)` when lifted with `0`.
3. **The wave, its claim, and its run budgets are unchanged.** Only the
   spawn step is chunked: `mark.py claim --wave` still claims or refuses
   the whole wave (D-059, D-069), and `mark.py` gains no `--wave-width`
   flag.
4. **`SKILL.md` and `contracts/execution.md`.** `SKILL.md` names the
   width bound beside the run budgets and changes step 2 to "at most 5
   per message" (starting the next message as one lands).
   `contracts/execution.md` gains `§ Wave width`: a wave is claimed
   whole and spawned in messages of at most `WAVE_WIDTH` payloads; a
   task released for a spawn that did not answer is re-spawned in the
   next message of the same wave, never a new wave.

**Consequences**. A provider rate limit on one spawn message costs at
most five spawns instead of the entire frontier, and a wide wave lands
across messages with `mark.py land` running per digest as before while
`graph.py` is re-run only after the last message lands. The cost if
wrong: a wide wave on an unlimited harness takes more messages —
`--wave-width 0` lifts the bound for that run. Pinned by
`skills/spec-design/tests/test_graph.py` (`Exec007MaxWavesTests` and
`WaveWidthTests`), `skills/spec-build/tests/test_run_budgets.py`, and
`tools/tests/test_parity.py`.
