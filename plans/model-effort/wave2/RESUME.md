# RESUME — Wave 2a hand-off note (matrix synthesis)

Written for the Wave 2a synthesizer on resume. Everything lives under `/tmp/sdk-model-effort/wave2/`. Nothing under the repo or `$HOME` was written.

## Pipeline (re-run in this order; both are stdlib-only and idempotent)

```
cd /tmp/sdk-model-effort/wave2 && python3 merge.py && python3 assemble.py
```

- `merge.py` reads every `*.md` in `../wave1/`, extracts the ```json rows, normalizes them, applies `calibration-overrides.json`, writes `matrix.json`, `matrix.md`, `appendix-c.md`. Exit 2 if a shown row has no step or effort; WARN lines list unmatched overrides and missing skills.
- `assemble.py` substitutes the `<!-- INCLUDE: … -->` markers in `draft-report.body.md` (the hand-written narrative) with the per-skill sections of `matrix.md` and the whole of `appendix-c.md`, and writes `draft-report.md`. **Edit the narrative in `draft-report.body.md`, never in `draft-report.md`** (it is regenerated).
- A calibration ruling is changed in two places: the ruling text in `calibration.md` and its entry in `calibration-overrides.json` (match on exact `skill` / `unit` / `lens_or_step` as they appear in `matrix.json`; a match that finds no row is a WARN so a renamed row cannot silently drop a ruling).

## State at hand-off (2026-12-01 15:41)

| File | Rows | Status |
|---|---|---|
| wave1/spec-discover.md | 9 | declared DONE by the coordinator; narrated |
| wave1/spec-define.md | 7 | declared DONE; narrated |
| wave1/spec-build.md | 15 (12 shown, 2 ride the spawn, 1 non-existent) | declared DONE; narrated |
| wave1/x1-tooling-pinning.md | — | declared DONE; used for § 4 and Appendix A |
| wave1/x3-evidence-and-intents.md | — | declared DONE; used for § 4 and Appendix B |
| wave1/spec-design.md | 18 (16 shown, 2 non-existent) | **landed during Wave 2a** (15:29, touched again 15:33); merged + narrated provisionally |
| wave1/spec-ship.md | 9 | **landed during Wave 2a** (15:13); merged + narrated provisionally |
| wave1/spec-release.md | 8 | **landed during Wave 2a** (15:13); merged + narrated provisionally |
| wave1/x2-harness-research.md | — | **landed during Wave 2a** (15:18); integrated into § 5 provisionally |
| wave1/spec-review.md | — | **not written yet** |
| wave2/droid-glm-memo.md | — | written by a sibling Wave 2b agent, not by Wave 2a; § 5 carries a TODO to reconcile with it |

The coordinator's brief listed spec-design, spec-ship, spec-release and x2 as "not yet written"; they landed while this draft was being built, so they were integrated rather than left as placeholders. Every place that depends on them is marked provisional or carries a TODO.

Calibration rulings C-1 to C-9 are in `calibration.md`; two move a cell: **C-1** analyst (spec-define, intent lens) balanced `economy / medium` → `standard / medium`; **C-5** auditor (spec-build, implementation-diff) balanced `standard / high` → `frontier / high`, cost-first effort medium → high, plus three quality-first cells adjusted (auditor = balanced; developer round 1's conditional frontier recorded but not carried; the panelist's Cynic-only frontier withdrawn). The analyst's own cells are kept in `matrix.json` as `analyst_balanced` / `analyst_quality_first`.

## Placeholders in draft-report.md (all are `<!-- TODO: … -->` lines)

1. § 1 role table: the seven `spec-review-*` rows (scout, correctness, security, quality, fixer, confirmer, verifier) — four cells each.
2. § 1: the spec-review session-effort phrase at the end of the orchestrator paragraph; item 9 of "What changes vs today".
3. § 3: the spec-review subsection (table + 3–6 lines of rationale).
4. § 3: one line each under spec-ship and spec-release — "confirm the report is final".
5. § 5: two lines — confirm x2 is final and run its probe; reconcile with `droid-glm-memo.md`.

## Steps to finish

1. **Wait for `../wave1/spec-review.md`**, then re-run the pipeline. Check the WARN list: only "no calibration-overrides" style warnings should remain; every override must match.
2. **Fill spec-review**: in `draft-report.body.md` replace the § 3 placeholder with `<!-- INCLUDE: matrix.md#spec-review -->` plus 3–6 rationale lines (rows that change vs today or deviate from the heuristic); fill the seven § 1 rows and the two other § 1 placeholders from the merged cells (archetype level = the heaviest lens or mode, C-2; session effort = the max over its orchestrator steps, C-4).
3. **Re-check calibration on the new report** (`calibration.md`): (a) C-5 — do any of the six read-only readers meet all four frontier clauses (reasoning high, blast high, no mechanical coverage of the substantive output, a confirm-stage that cannot see an omission)? The confirmer/verifier stages exist to re-check a finding, so a *lens* miss is probably not silent — but the quality lens's recorded under-rating (spec-review e2, 2026-10-04) is the kit's one role-quality event; decide and rule. (b) C-1/C-9 — the fixer authors code like the developer; its `model: inherit` is unpinned today (x1 § 2.1: the "reviewer lock" test covers the six readers only). (c) Add entries to `calibration-overrides.json` for any row a ruling moves or confirms; never edit `matrix.md` by hand.
4. **Confirm the provisional reports are final**: compare each file's sha256 prefix in `matrix.json` → `sources` with the file on disk (`shasum -a 256 ../wave1/<report> | cut -c1-12`); if one moved, re-read its § 3 table and the rationale lines under it in § 3 of the report. Then delete the four "confirm … is final" TODOs.
5. **§ 5**: confirm x2 is final; reconcile with `droid-glm-memo.md` (defer to it on routing details; keep in § 5 only what the matrix asks the orchestrator to pass); delete the two TODOs. Keep the GLM model names in § 5 only.
6. **Re-run** `python3 merge.py && python3 assemble.py`; check `grep -n 'TODO' draft-report.md` returns nothing; check `grep -n '^## '` shows exactly the eight sections; check § 2 stays ≤ 40 lines; check no provider model name appears outside § 5 (`sonnet` as *today's line* is allowed).
7. Return to the coordinator: file paths, row counts per skill, the rulings in ≤ 10 lines, anything still open.

## Could not do / caveats

- spec-review was not on disk, so seven of the fifteen roles are placeholders.
- The four reports that landed mid-run were integrated from their on-disk state, not from a coordinator-declared final version.
- `merge.py` normalizes only what the analysts wrote; where an analyst gave no cost-first or quality-first variant the cell is `—` (quality-first renders `— (= balanced)`). Nothing was invented to fill a gap.
- The downstream "coarse" label is derived from the analyst's raw string by a stated rule (`calibration.md`, Normalization rules); the raw string is kept in `matrix.json`.
