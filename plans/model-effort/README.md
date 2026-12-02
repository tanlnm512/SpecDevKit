# Working papers — model step / effort per task

This directory archives the working papers of the per-task model-step and
reasoning-effort analysis for SpecDevKit (November–December 2026): the
evidence wave (`wave1/`), the synthesis wave with its census, calibration
and merge tooling (`wave2/`), the review wave (`wave3/`), the pre-run
fix round (`fix/`), and the Droid tier-block probe and save verification
records (`droid/`). The analysis's final, canonical report lives one level
up at `plans/model-effort-matrix.md`; everything here fed that report.
Nothing in this archive is executed by the kit or its test suites — the
scripts are analysis-time and validation-time tooling kept as records.

This README.md indexes every top-level entry in the archive.

## Canonical status (O-1)

`wave2/final-report.md` and `plans/model-effort-matrix.md` are the same
report. The copy committed at `plans/model-effort-matrix.md` is the
**canonical** one: it is `wave2/final-report.md` as assembled by
`assemble.py`, plus 24 hand edits (the Appendix C census-gap block, the
Wave 4 reconciliation notes, and later cell fixes). The archive's
`wave2/final-report.md` and `wave2/draft-report.md` are historical
snapshots, not the live document. `assemble.py` must never be re-run over
the canonical report — it would overwrite the hand edits. To change the
report, edit `plans/model-effort-matrix.md` by hand; to regenerate its
generated companions (`wave2/matrix.json`, `wave2/matrix.md`,
`wave2/appendix-c.md`), run `wave2/merge.py`, which never touches the
report.

## Nits closed (O-2, O-3, O-4)

The wave3 review's open items are closed on the archived copies;
`merge.py` was re-run over this archive, `assemble.py` was not:

- **O-2** — the seven census-gap units of `wave3/census-gaps.md` were
  added as `added_rows` in `wave2/calibration-overrides.json` (eight
  entries beside the pre-existing `R-7` row) and `merge.py` re-run:
  `matrix.json` now holds 90 rows (83 + 7) with no warnings, and
  `matrix.md` / `appendix-c.md` are regenerated from it.
- **O-3** — the correctness brief's balanced cell is step-up / high, via
  an `overrides` entry for `spec-review` / `correctness` / `lens` and
  the five canonical-report cells that state it.
- **O-4** — the memo's `HARNESS-FACTS.md` citations are right by
  content, checked against `main`. The final memo already cited
  `HARNESS-FACTS.md:39` (the structured-ask row) at its four
  structured-ask passages (lines 592, 856, 873, 933), so O-4 was already
  satisfied there; the three user-contact quotes (lines 441, 478, 675)
  quote the user-contact row and stay `HARNESS-FACTS.md:43`. F0.2 had
  flipped those three to `:39` (O-4 read against the wrong row); F0.3
  restored `:43` at them. `wave3/memo-critique.md` and
  `fix/design-decisions.md` keep the old cites as records.

## Index

### `wave1/` — evidence wave (ten reports)

Per-skill task inventories with model/effort evidence for the seven
skills, plus three cross-cutting studies.

- `spec-build.md` … `spec-ship.md` — one report per skill (spec-build,
  spec-define, spec-design, spec-discover, spec-release, spec-review,
  spec-ship): task inventory and model/effort evidence.
- `x1-tooling-pinning.md` — the tooling and pinning surface: what the
  generators and test suites pin about models and efforts today.
- `x2-harness-research.md` — per-agent model and effort fields in each
  harness's documentation (external docs, fetched 2026-12-01).
- `x3-evidence-and-intents.md` — recorded evidence and planning intents
  bearing on per-role model/effort.

### `wave2/` — synthesis wave (sixteen files)

The census of tasks, the calibration rulings, the merged matrix and its
scripts, and the assembled report drafts.

- `RESUME.md` — Wave 2a hand-off note for the matrix synthesis.
- `census.md` / `census.json` — the census of tasks (Wave 2c) and its
  machine-readable form.
- `census-diff.txt` / `census_diff.py` — the diff between census runs and
  the script that produced it.
- `calibration.md` — cross-analyst calibration rulings (revised).
- `calibration-overrides.json` — the per-unit overrides `merge.py` applies
  on top of the wave1 evidence.
- `merge.py` — merges the wave1 evidence with
  `calibration-overrides.json` into `matrix.json`, `matrix.md` and
  `appendix-c.md`. Its default paths point at the original `/tmp` tree;
  pass `--wave1`/`--wave2` to run it over this archive.
- `matrix.json` / `matrix.md` / `appendix-c.md` — the merged matrix
  (machine form, rendered table, per-unit evidence appendix).
- `draft-report.body.md` / `draft-report.md` — assembled report drafts.
- `assemble.py` — assembles `draft-report.md` from the body and the
  generated companions. Do not re-run it (see O-1 above).
- `final-report.md` — the assembled Wave 2 report; its hand-edited,
  canonical copy is `plans/model-effort-matrix.md`.
- `droid-glm-memo.md` — the Droid + GLM feasibility memo: making the
  per-task matrix real on the owner's harness.

### `wave3/` — review wave (five reports)

- `census-gaps.md` — the seven spawn units the census left unscored.
- `final-review.md` — Wave 4 final review and reconciliation of
  `wave2/final-report.md`.
- `matrix-critique.md` — critique of the six-skill draft matrix.
- `memo-critique.md` — critique of the Droid + GLM memo.
- `source-verification.md` — verification of the x1 (kit pins) and x2
  (harness docs) sources.

### `fix/` — pre-run fix round (fourteen files)

- `design-decisions.md` — the binding design decisions for landing the
  matrix and closing the open items (behaviour rulings are § 8; Droid is
  § 10; working papers are § 11; milestones are § 12).
- `waveA/` — five Wave A scoping reports: `a1-tooling.md` (generator and
  pin changes), `a2-carriers.md` (payload and ledger carriers),
  `a3-conventions.md` (kit conventions and eval staleness),
  `a4-harness-grammar.md` (what each harness can express),
  `a5-behaviour.md` (five kit behaviour changes).
- `readiness/` — three readiness reports (`grade-baseline.md` — the kit
  grade report; `r1-dependencies.md` — toolchain and baseline suites;
  `r2-validation.md` — validation readiness of every surface) and the
  five small validation drivers used to exercise them: `validate.sh`
  (end-to-end surface check), `gen-loop.sh` (generator loop),
  `emit-payloads.py`, `ledger-and-ship.py`, `review-asks.py`. The drivers
  are records of how the surfaces were validated, not kit tooling.

### `droid/` — Droid tier-block probe and save verification (two records)

- `probe-results.md` — non-persistent Droid tier-block probe results
  (M4 F4.1): subagent session-record discovery under
  `~/.factory/sessions/`, core three-call `complexity` probe (`medium` /
  `heavy` / omitted), and follow-up checks (`explorer` with a full kit
  brief, project `settings.local.json`, resumed-subagent re-resolution) —
  **PASS**.
- `save-verify.md` — persistent `~/.factory/settings.json` backup
  (`settings.json.bak-2026-12-02`) and `subagentModelSettings` save
  (`custom:glm-5.4` at `low` / `high` / `max`), read-back validation, and
  two live kit spawns (`medium`: `spec-discover` panelist; `heavy`:
  `spec-review` correctness lens) verified directly on Droid's session
  records (M4 F4.2) — **PASS**.

## What was excluded, and why

The source tree held material that does not belong in a tracked archive;
it was deliberately left out:

- run logs (`*.log`, and the log directory `fix/readiness/logs/`);
- `.DS_Store` finder metadata (none existed at copy time);
- `fix/readiness/work/` — the validation scratch work directory;
- `fix/readiness/repo-copy/` — a full copy of this repository;
- `fix/readiness/gen-head/` — a captured snapshot of generator output;
- `fix/readiness/{conc-1,conc-2,run1}/` — `validate.sh` scratch trees
  (repo copies, generator output, harness home trees, per-step logs);
- anything holding a nested `.git` or a `skills/` + `tools/` mirror of
  the repository.

## Volatile source

These files were copied on 2026-12-02 from
`/tmp/sdk-model-effort/{wave1,wave2,wave3,fix}`, a scratch tree that can
be wiped at any time. This archive is the durable, tracked copy; the
sources are read-only and will not be updated. Each archived file is
byte-identical to its source as of that date; later corrections are
visible in git history.
