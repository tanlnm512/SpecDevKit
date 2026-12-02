# D-079: the light form's lens briefs and panel protocol ship in spec-build as byte-identical twins

**Context**. `contracts/delivery-pass.md` § 3 describes a light-form
review for changes where a full `/spec-review branch` oracle run is out
of proportion to the change: spawning the three review lens briefs
(`spec-review-correctness`, `spec-review-security`,
`spec-review-quality`) directly on the diff. Because every skill
packages alone (marketplace `source: ./skills/<name>`), a
`spec-build`-only install shipped none of those three briefs and did
not ship `protocol/panel-protocol.md`, which every lens brief cites
("`panel-protocol.md` in this skill's `protocol/` dir"). The contract
also left two carrier facts implicit: what the light form replaces and
which diff file the lenses read.

**Decision**:

1. **Byte-identical twins in `spec-build`.** `skills/spec-build/` ships
   `agents/spec-review-correctness.md`, `agents/spec-review-security.md`,
   `agents/spec-review-quality.md`, and `protocol/panel-protocol.md` as
   byte-identical copies of `skills/spec-review/`'s files — matching the
   twin packaging already used for `agents/auditor.md` (with
   `spec-design`) and `scripts/gate.sh` / `scripts/gate_helpers.py`
   (with `spec-review`).
2. **Parity, sync-gate, and grammar pins.** `tools/tests/test_parity.py`
   adds all four paths to `ArchetypeParityTests.SHIPPED["spec-build"]`
   and adds a twin parity rule comparing `spec-build`'s copies against
   `spec-review`'s. `tools/tests/test_sync.py` adds a divergent-twin
   fixture proving `tools/sync.sh`'s `def_dedup_gate` refuses a
   divergent twin in preflight with zero writes.
   `tools/tests/test_brief_grammar.py` updates the shipped brief count
   from 17 to 20. `AGENTS.md` updates the execute archetype list to
   `execute: developer, auditor, correctness, security, quality`.
3. **Delivery-pass contract (`contracts/delivery-pass.md` § 3).** Names
   the three shipped briefs (`agents/spec-review-correctness.md`,
   `agents/spec-review-security.md`, `agents/spec-review-quality.md`)
   and `protocol/panel-protocol.md`; states that the light form replaces
   the `/spec-review branch` run and **never the auditor** (the
   auditor's implementation-diff review always runs); and names
   `reviewer-diff.patch` as the diff the lenses read (the same patch
   `--emit-spawns` writes for the auditor, its absolute path leading
   each payload).

**Consequences**. A `spec-build`-only install can run the light form
self-contained with independent read-only lens reviewers. Because
`tools/sync.sh` walks `skills/*/` in alphabetical order, `spec-build`
becomes the first owner of `spec-review-{correctness,security,quality}.md`
in flat def roots: any edit to those briefs in `spec-review` must be
copied into `spec-build` in the same change, or both `test_parity.py`
and `sync.sh`'s preflight dedup gate refuse it. The cost if wrong:
editing a lens brief or `panel-protocol.md` updates two paths instead
of one, and `spec-build` ships four extra markdown files — acceptable
to preserve standalone packaging and independent review. Pinned by
`tools/tests/test_parity.py`, `tools/tests/test_sync.py`,
`tools/tests/test_brief_grammar.py`, and `tools/drift-check.py`.
