# D-033: confirmation fans out in batches of at most five confirmers per message

Full mode confirmed "one independent confirmer per kept finding" with no
fan-out cap. Because `STAGES` records one `confirm-<F-id>` checkpoint
per finding (D-020), a review keeping many findings could spawn dozens
of confirmers in one harness message, so a single provider rate limit
failed them together and spent retries across the wave (D-025, three
retries per stage).

**Decision**:

1. **Batches of at most 5 in `contracts/run-sequence.md` (§ Mode, Order
   step 5, and § Resume).** Confirmation fans out in **batches of at
   most 5 findings**: one message per batch, one fresh confirmer per
   finding, in kept order, starting the next batch only once the last
   has answered. Each finding still saves its own `confirm-<F-id>`
   stage. When `run-resume` lands in confirmation, the remaining
   unsaved kept findings are batched the same way — at most 5 per
   message, in kept order.
2. **Kept order stands without a secondary threshold.** There is no
   "above 20" severity-reorder or owner-ask stop; every kept finding
   runs in kept order under the same batch-of-5 rule.
3. **Concise mirror in `SKILL.md` § Run sequence** (no `D-###` id in
   `SKILL.md`).
4. **No oracle code change.** `review_orchestrator.py` keeps `STAGES`,
   `_next_stage`, `crosslens`, and `confirm_before_spawn` (project-mode
   sharding) unchanged; batching lives with the driving session, as the
   per-stage retry loop does (D-025).

**Consequences**: the widest confirmation message is bounded at 5
confirmers, limiting rate-limit blast radius while preserving
per-finding independence (D-002), intent-blind asks (D-020), and
per-finding resume granularity. The cost if wrong: a review with many
kept findings takes more sequential messages to confirm. Pinned by
`ConfirmerBatchingContractTests::test_run_sequence_pins_confirmer_batches_of_five`
and `::test_skill_md_mirrors_confirmer_batch_cap`.
