# D-034: the two carrier facts — fast mode runs no triage or cross-lens; a fix-review finding waits for the next round's fixer

Two run-sequence lines left how a run actually behaves unstated. (1)
§ Mode named fast mode's one general reviewer and inline confirmation,
but said nothing about triage and the cross-lens pass — while
`_next_stage` reserves `triage-general` and `crosslens` slots for a
fast run too, so a resumed fast run could read as though a triage
spawn and a cross-lens pass run there. (2) The fix loop's fresh-eyes
fix-review stage mints findings inside a round (`fix-review-N`,
D-013) — after that round's verify stage — and nothing said who
confirms or triages them before the run continues.

**Decision**:

1. **Fast mode runs no triage spawn and no cross-lens pass.** § Mode
   says so: the two resume slots a fast run reserves
   (`triage-general`, `crosslens`) are placeholders the session
   skips — no spawn, no dedupe; their stage data is saved only so the
   resume skeleton advances, and the general reviewer's findings go
   straight to inline confirmation. The explanation lives as the
   `_next_stage` docstring (`review_orchestrator.py`), the one place
   the skeleton is built. `STAGES`, `_next_stage` and the stage
   vocabulary are unchanged — one skeleton serves both modes.
2. **A fix-review finding enters `tracked` unconfirmed and waits for
   the next round's fixer.** Order step 7 says so: a `fix-review-N`
   finding is not confirmed and not triaged before the next round —
   it enters `tracked` with `fix: pending`, the report labels it
   `unconfirmed`, and the next round's fixer acts on it (that round's
   verifier then judges the fix like any other). No confirmer and no
   extra stage run for it; at loop end an unconfirmed, unresolved
   `fix-review-N` floors the recommendation at `human` like any
   unconfirmed finding (D-021).

**Consequences**: a fast run's shape is stated — one reviewer, inline
confirmation, no triage or cross-lens machinery — and a fresh-eyes
finding can no longer be mistaken for a confirmed one: it rides into
the next round as pending work and lands in the report labelled
unconfirmed for the owner to adjudicate. The cost if wrong: a
next-round fixer acting on an unconfirmed finding fixes something the
fresh-eyes stage got wrong — the label and the D-021 floor keep that
visible. Pinned by `CarrierFactsContractTests::
test_run_sequence_states_the_fast_mode_placeholders` and
`::test_run_sequence_states_the_fix_review_carrier_fact`.
