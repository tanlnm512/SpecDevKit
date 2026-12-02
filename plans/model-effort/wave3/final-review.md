# Final review and reconcile — `wave2/final-report.md` (Wave 4)

_2026-12-01, 17:08–17:35. Last pass: review of the candidate report end to end, application of the three Wave 3 critiques and the census-gap pass, and a rebuild of § 5 from the memo's final state. Nothing goes to another agent: every finding below is either fixed in place or listed as open._

## Ground rules observed

- READ-ONLY on the repo (`git status --short` → 0 dirty files at the end) and on `$HOME` (no settings written, no `droid` command run). No git writes.
- Files written: `/tmp/sdk-model-effort/wave2/final-report.md` (in place) and this log. The pipeline (`merge.py`, `assemble.py`, `draft-report.body.md`, `draft-report.md`, `matrix.*`, `appendix-c.md`) was **not** re-run — no matrix value changed. `droid-glm-memo.md`, `census.*`, `census-gaps.md` and the other Wave 3 files were not modified.
- One scratch helper (`wave3/_quotecheck.py`, a quote-presence checker) was created earlier in the pass and **deleted** at the end; its results are recorded below.
- Vocabulary: step labels `economy · standard · step-up` only; *effort* = reasoning effort; every D-number carries its skill; no provider model name outside § 5 (`sonnet` as today's brief line and the memo filename excepted); no key, token or base URL printed anywhere.

## Inputs, at the state they were used

| Input | State | Used for |
|---|---|---|
| `wave2/final-report.md` | 517 lines, byte-identical to `draft-report.md` at the start; **549 lines** at the end | the deliverable |
| `wave2/droid-glm-memo.md` | mtime 17:07:43, 106,139 bytes, 1,371 lines, sha256 prefix `d043f2c75a770f24` — unchanged from 17:18 through 17:31 (re-checked three times) | § 5 rebuild (read in full) |
| `wave3/matrix-critique.md` | 14 findings | § 2 rulings wording, § 1 cells, "not followed" paragraph |
| `wave3/source-verification.md` | 14 corrections | verified applied (quote check below) |
| `wave3/memo-critique.md` | 1 blocker, 6 should-fix, 5 nits; recommends (b′) | § 5 rebuild scope |
| `wave3/census-gaps.md` | complete (483 lines; summary table + 7-row JSON block) | Census gaps integration |
| `wave2/census-diff.txt` | TOTALS covered 84 (weak 13, generic 3) · missing 36 · extra 9 · never-scored 1; 26 of 36 role×lens at diff time | coverage statement |

## Checks run

1. **Rulings audit (R-1 … R-19, C-1 … C-9).** Each ruling checked against `calibration.md` and the matrix cells it names: all applied as described (R-4 standard / medium on push / cut / publish; R-7 `Mode: fast` row present; R-10 three quality-brief rows attributed to the brief; R-12 scout economy / medium; R-13 confirmer / verifier / fixer; R-14 no `frontier` step label; R-16 counts 83 / 76). No change needed.
2. **Internal consistency** § 1 role table ↔ § 3 tables ↔ Appendix C ↔ `matrix.json`: consistent for every cell checked (the empty `quality_first` / `cost_first` strings render as the balanced value by design). Counts 83 rows / 76 shown verified; 30 spawned shown rows (29 distinct) verified.
3. **Quote spot-check.** 20+ rows mechanically with the scratch checker, then by hand where it flagged. Every mechanical MISS / WINDOW flag was an artifact (line-wrapped quotes, markdown bold, emoji, ` / ` joins). Confirmed by hand — **16 rows, 0 unresolved**:
   `spec-review-correctness.md:41-44` · `spec-review-quality.md:112-113` · `mark.py:659-660` · `rule-ledger.md:19` · `graph.py:306-311`, `:1579`, `:1586` · `i1.md:14` · `open-items.md:77-78` · `review_orchestrator.py:1827-1828`, `:2126-2127`, `:2054-2057`, `:1992-1998` · `run-sequence.md:119` · release `SKILL.md:68` · `audit.py:2270`, `:2274` · `delivery-pass.md:74-79` · `sizing.md:10-18` (after the fix in F-6).
   One wrong citation found: `references/sizing.md:31-33` (F-6). One critic fix verified in place (release `SKILL.md:68`).
4. **§ 5 citations carried from the memo, verified against the repo in this pass** (the memo's own quotes were not re-trusted blindly): spec-build `SKILL.md:157-158` ("Spawn exactly the emitted payloads in ONE message — one developer each"), `:191-197` ("A spawn that did not answer is not a failed implementation"; three retries per task), `:242-244` (say so in the run output when no stronger model); spec-review `contracts/run-sequence.md:45` ("A failed call is not a round"); `specstate.py:862-863` (`BUDGET_SPAWNS = 30`, `BUDGET_MINUTES = 120`); `tools/agent-defs.py:169` (`"model: inherit"`); **spec-design D-007** ("the fallback spawn strips the frontmatter and uses the body as the system prompt" — the attribution is right, it is the merged-agent-files ADR); HARNESS-FACTS rows :36, :65 (dangling `droid-modes.md` pointers), :70, :85 (request ≠ answer), :73 (zcode, spec-design D-047), :75, :78; spec-build D-060 d3 and spec-review D-030 (instructions carry no `D-###`); commit `1949401` (the spec-to-prod split). All confirmed; two precision fixes applied (F-18).
5. **Census-gap rows**: the seven cells, carriers and rubric scores in § 3 / Appendix C were copied from `census-gaps.md`'s summary table and its JSON block (parsed) — no score invented.
6. **Final gate** (results in the last section).

## Findings — severity · location · disposition

| # | Sev | Location | Finding | Disposition |
|---|---|---|---|---|
| F-1 | **blocker** (memo-critique 1) | § 5 whole; § 1 item 11 | § 5 presented by-rank (b) as the mapping; the memo's final state recommends (b′) "a step up buys max" | **Fixed** — § 5 rebuilt under (b′), (b) and (a) kept as alternatives with their trades; item 11 rewritten |
| F-2 | high | § 5 | Stale against the memo: no wave-survivability analysis, no per-skill session table, no probe Step 0, no carry-path cost, no unverified list | **Fixed** — all present in the rebuild (59 lines) |
| F-3 | high (critic 14) | § 1 role table, analyst | Quality-first read `standard / high` for all three lenses; research is high, intent and constitution medium | **Fixed** |
| F-4 | medium | § 1 role table, architect · integrator | Architect cost-first did not show plan / tasks (`— (none offered)`, `— (economy barred)`); integrator cells not split per mode | **Fixed** per R-5 and C-2 |
| F-5 | medium | § 1 item 11 | Counted "25 of 30 rows → heavy" (the (b) reading) | **Fixed** — 13 heavy · 20 medium · 0 light of the memo's 33 units |
| F-6 | medium | § 3 spec-design, Orchestrator bullet | `references/sizing.md:31-33` cited for the Tier: tiny waiver; those lines are `Mode: fast`; the waiver is `:10-18` | **Fixed** (verified) |
| F-7 | medium (critic 9) | § 3 spec-build bullet 1 | Said heuristic 3's permission "does not exist"; it exists and is not taken | **Fixed** (reworded) |
| F-8 | medium | § 2 coverage + disposition table; § 3; Appendix B 13; Appendix C; § 1 items 6, 7, 12 and three lens rows | Seven census units "Not re-scored"; coverage said 26 of 36 | **Fixed** — Census gaps table + four bullets in § 3; seven `[census-gap]` lines in Appendix C; coverage now **36 of 36**; Appendix B 13 rewritten; § 1 updated |
| F-9 | low | § 2 | *effort* (reasoning) vs the kit's `**Effort**` header (agent-count tier) not disambiguated | **Fixed** — "Two different 'efforts'" paragraph |
| F-10 | low (critic 7, and the dissent record) | § 2 C-3, C-5; new paragraph | C-3 ladder wording loose; C-5 lacked the build-auditor nuance; no record of where the critic was not followed | **Fixed** |
| F-11 | low (critic 6) | § 4 item 9 | Per-role inline-fallback footnote proposed | **Fixed** — one sentence in item 9 (spec-ship `SKILL.md:162-163`, spec-release `SKILL.md:87`, verified) |
| F-12 | low | Appendix A (a) 2 | D-097 note did not say which skill's ADR sequence it extends | **Fixed** — names spec-design D-012 / D-016 / D-068 / D-087 |
| F-13 | low (critic 13) | § 1 | No glossary of the report's own terms | **Fixed** — "Terms used throughout" line (`inherit`, `@smol`, lens, wave, digest, confirm stage, dod, eval case names) |
| F-14 | low | § 1 | Reader could take the step-up cells or the effort column as landable lines, or the cells as measured | **Fixed** — "Three caveats to read with the table" |
| F-15 | low | § 3 spec-define bullet | Used the harness level word `max` for the session outside § 5 | **Fixed** — "deepest reasoning level (step-up / high on this ladder)" |
| F-16 | low | § 1 item 11; Appendix A (c) 5 | Provider names outside § 5 (`GLM`, `` `model: opus` ``) | **Fixed** — both removed |
| F-17 | low | § 5 wave paragraph | *frontier* used outside the rename note / verbatim labels | **Fixed** — "a ready set wider than five tasks" |
| F-18 | low | § 5 | `SKILL.md:157` spanned two lines; HARNESS-FACTS :70 / :85 sentence overstated ("never an agent's self-report") | **Fixed** — `:157-158`; sentence now matches the rows (request ≠ answer) |
| F-19 | low | § 3 spec-discover bullet 2 | Withdrawn `economy / high` cells not accounted for | **Fixed** — "kept in `matrix.json`, †R-8" |
| F-20 | info | whole file | `final-report.md` now diverges from `draft-report.md` / `draft-report.body.md` by design | **Open** (O-1) |
| F-21 | info | memo-critique nit 8 | HARNESS-FACTS "kit names no harness" is `:39`, not `:43` | **Open, not mine** — memo is stable and off-limits; the report does not cite that fact |

**Fixed 19 · open 2** (one is a decision for the owner, one is in a file I may not touch).

## Every change to `final-report.md`, in order, with its reason

1. § 1 role table — analyst quality-first cell split by lens (F-3); architect cost-first per lens (F-4); integrator cells per mode (F-4).
2. § 1 — "Terms used throughout" paragraph added after the table (F-13).
3. § 1 orchestrator paragraph — the step-up sessions described as "the strongest model at the deepest reasoning level (`high` on this ladder, which the owner's harness renders as its top level; § 5)" (F-1 consistency).
4. § 1 — "Three caveats to read with the table" added after item 11 (F-14).
5. § 2 Ladder — rename note extended with the two verbatim labels and their sources (spec-define `references/grilling.md:21`, `GLOSSARY.md:58`) (R-14 traceability).
6. § 2 — "Two different 'efforts'" paragraph (F-9).
7. § 2 — C-3 sharpened; C-5 extended with the build-auditor nuance; "Where the Wave 3 critic was not followed" paragraph (F-10).
8. § 3 spec-discover bullet 2 reworded (F-19); bullet 4 extended with the researcher's census-gap cell (F-8).
9. § 3 spec-define bullet — harness level word removed (F-15).
10. § 3 spec-design Orchestrator bullet — citation `sizing.md:31-33` → `:10-18`; "so under quality-first the `/spec-design` session runs on the strongest model at the deepest reasoning level" (F-6).
11. § 3 spec-build bullet 1 reworded (F-7); new bullet for the light-form review (F-8).
12. § 3 spec-review "What changes" bullet — the three census-gap step-up asks added (F-8).
13. § 3 — new subsection **"Census gaps — the seven units scored outside the matrix"**: 7-row table (carrier, five scores, downstream check, three columns, confidence, Droid tier) + four bullets (no lens cheaper in a thinner form; loop-final confirms its disposition; researcher = cost-first's second economy unit; four facts still not established) (F-8).
14. § 4 item 9 — inline-fallback sentence (F-11).
15. § 5 — **rebuilt whole** (59 lines, was 66): today's state; the lever; (b′) with (b), (a), (a′); the settings block (model IDs only); every spawned unit → tier; counts on both bases; six hazards; wave survivability; session recommendation per skill; carry path with its cost; the probe; what remains unverified; one per-harness sentence and one import correction (F-1, F-2, F-17, F-18).
16. § 1 item 11 rewritten for (b′); item 12 added for the census-gap units (F-5, F-8).
17. § 1 items 6 and 7 extended with the census-gap asks (F-8).
18. § 1 role table — correctness, security and quality rows gain their census-gap asks in the lens column and cells; balanced correctness → step-up / high `[census-gap]`; confidence "medium · low (light-form)" (F-8).
19. Status line — Wave 4 reconciliation, the 36-of-36 closure, memo (b′), pointer to this log.
20. § 2 coverage paragraph — 26 → 29 → 36 of 36; 59 of 84 steps; disposition rows for light-form / fast-mode / fresh-eyes, `loop-final`, researcher rewritten from "Not re-scored" / "rides" to "Closed by the census-gap pass" (F-8).
21. Appendix B item 13 rewritten (F-8).
22. Appendix C — intro sentence about the hand-added rows; "Census gaps" block with seven `[census-gap]` lines; trailing blank lines trimmed so the file ends with one newline (F-8).
23. Appendix A (a) 2 — D-097 note (F-12); Appendix A (c) 5 — provider id removed (F-16).
24. § 1 item 11 — "GLM" removed (F-16).

## Open items (for the owner)

- **O-1 Pipeline divergence.** `final-report.md` carries 24 hand edits that `draft-report.body.md` does not; a re-run of `assemble.py` would overwrite them. Either fold the narrative edits back into `draft-report.body.md` or treat `final-report.md` as canonical. Not done here: `draft-report.body.md` is outside my write list and no matrix value changed.
- **O-2 Census-gap rows live outside the pipeline.** The seven cells are in § 3 and Appendix C by hand, not in `matrix.json`. To bring them in: add them as `added_rows` in `calibration-overrides.json` and re-run `merge.py` + `assemble.py` (then re-apply O-1).
- **O-3 One balanced cell moved outside the matrix**: by C-2 the correctness brief's balanced step is step-up / high (its fast-mode `general` ask has no confirm stage). Flagged `[census-gap]` in § 1; accept or keep the matrix's standard / high.
- **O-4 The memo's own nit** (HARNESS-FACTS line number `:43` → `:39`) stands in `droid-glm-memo.md`; untouched by rule.
- **O-5 Unverified on the Droid side** (the memo's § 9, carried verbatim into § 5): `custom:` ids accepted by the tier table; glm-5.4's effort set and default; where Droid records a subagent's resolved effort; resumed-subagent re-resolution; whether lower effort eases `model_rate_limited`; per-skill session effort pinning. The probe in § 5 closes the first three.
- **O-6 Per-harness sentence in § 5** (omp, Claude Code, zcode, OpenCode, Kilo, Codex, Gemini CLI) is read from the memo's § 6 and was not re-fetched in this pass.

## Final gate

- `frontier`: 5 hits — the § 2 rename note (`:62`) and the two verbatim row labels in § 3 (`:132`, `:154`) and Appendix C (`:452`, `:464`). No step-label use.
- `TODO` / `FIXME` / `TBD`: 0.
- Headings: all 8 present — `## 1.` Summary, `## 2.` Method, `## 3.` The matrix, `## 4.` Cross-cutting findings, `## 5.` Applying it on Droid + GLM, `## 6.` Appendix A, `## 7.` Appendix B, `## 8.` Appendix C.
- § 1 role table: exactly 15 rows. 12 markdown tables, every row with its header's cell count.
- Provider names outside § 5: none (the memo filename on line 3 only). `max` outside § 5: none. `sonnet`: 11 lines, every hit as today's brief line, the rubric exemption, or the test's `sonnet+1` literal.
- No key, token or base URL anywhere; the settings block carries model IDs only.
- § 5: 59 lines (< 120). File: **549 lines**, ends with one newline.

## § 5 under (b′) — the counts it states

- Memo's basis (quality brief counted once): **33 units — light 0 · medium 20 · heavy 13** (six skills 19 distinct units in 20 rows: 5 / 14; spec-review's seven roles 3 / 4; census-gap units 5 / 2).
- Per ask (the tier rides the call): **36 spawn asks — light 0 · medium 22 · heavy 14**.
- Session per skill, quality-first: spec-define `max`, spec-design `max`, the other five `high`, all on glm-5.4.
- Largest fixed-width wave at `max` under (b′): 3 (the review lens panel; 2 when the quality lens spawn takes its own cell); build wave, discover panel and confirmer fan-out run at `high`.

## The final 15-row table (brief · quality-first)

| Brief | Quality-first |
|---|---|
| `spec-analyst` | standard / high (research) · standard / medium (intent, constitution) |
| `spec-architect` | standard / high †R-5 |
| `spec-tester` | standard / high |
| `spec-auditor` | step-up / high |
| `spec-developer` | standard / high (rounds 1–3) · step-up / high (round 4) †R-6 |
| `spec-panelist` | standard / high |
| `spec-review-scout` | economy / medium †R-12 |
| `spec-review-correctness` | step-up / high †R-11 |
| `spec-review-security` | step-up / high †R-11 |
| `spec-review-quality` | step-up / high (triage, final assessment, fix-loop final assessment) †R-10 · standard / high (lens, light-form) · standard / medium (crosslens) |
| `spec-review-fixer` | standard / high †R-13 |
| `spec-review-confirmer` | standard / high †R-13 |
| `spec-review-verifier` | standard / high †R-13 |
| `spec-integrator` | step-up / high (threads) · standard / medium (pr-text) |
| `spec-release-manager` | step-up / high |
