# D-014: assign the panelist brief to `effort: high` and carry the payload header pair in the run contract

`agents/panelist.md` carried `model: inherit` with no `effort:` line,
and because `spec-discover` ships no payload builder script, its
stage-2 payload contract (`contracts/run.md`) carried no model-step or
reasoning-effort lines. Spec-design D-097, D-098, and D-100 standardize
both across every skill in the kit.

**Decision** (adopts spec-design D-100):

1. **`agents/panelist.md` keeps `model: inherit` and adds `effort: high`.**
   All three panelist lenses (visionary, cynic, minimalist) run at
   standard model step and high reasoning effort.
2. **`contracts/run.md` § The stage-2 payload contract adds the
   universal header pair as item 1.** Every panelist spawn opens with
   `- Model step: standard` and `- Reasoning effort: high` ahead of the
   problem restatement; the no-file-read fallback updates its item
   numbers to items 3–4 (`protocol/lenses.md` and
   `protocol/panel-protocol.md`).

**Consequences**: every panelist spawn states its model step and
reasoning effort uniformly with the rest of the kit, both in its brief
frontmatter (picked up by `omp-defs.py` and Claude Code) and at the top
of the session-composed payload. The cost if wrong: the contract list
is prose that the session follows — nothing in `spec-discover` checks
the composed spawn message at runtime — and the header pair names the
request rather than verifying what answered. Pinned by
`skills/spec-discover/tests/test_flow_contracts.py`
`PanelContractTests::test_panelist_brief_is_def_generator_compatible`
and `::test_run_contract_pins_panelist_model_step_and_effort_pair`.
