# Calibration across analysts — rulings (revised)

Scope: all seven Wave 1 skill reports (spec-discover 9 rows, spec-define 7, spec-design 18, spec-build 15 + 1 added by R-7, spec-review 12 (2 re-attributed into 4 rows by R-10), spec-ship 9, spec-release 8 — 83 rows in `matrix.json`, 76 shown). Rulings are applied to the matrix mechanically by `merge.py` through `calibration-overrides.json` (a row a ruling moved or confirmed carries a `†C-n` / `†R-n` in `matrix.md`; the analyst's own cell is kept in `matrix.json` as `analyst_<field>`).

Vocabulary (binding): **step** = economy (today `sonnet` in a brief, omp `@smol`) | standard (`inherit`, the session's model) | **step-up** (one model step up, the kit's `<model>+1`). The word *frontier* is not a step label: `GLOSSARY.md:58` reserves it for the graph's ready nodes. The six earlier Wave 1 reports wrote `frontier` for the top step; `merge.py` normalizes it (R-14). **Effort** = low | medium | high. **Heuristic** = the five rules Wave 1 was given (1 step from reasoning depth, step-up only with high blast and no mechanical check or a silent miss; 2 format precision high means never economy; 3 mechanical verification or a confirm-stage permits one step cheaper *or* lower effort; 4 outward or irreversible means at least standard + medium; 5 effort by work class).

**Where a ruling and the critic disagree, the ruling wins** (`wave3/matrix-critique.md`). The places: finding 3 (the critic wanted the architect's cost-first at standard / high for the merged spawn — R-5 sets standard / medium); finding 4's "either … or" (R-2 takes the blast correction and keeps the step-up, so C-4's "none earned" is revised rather than the cells blanked); finding 6 (the inline-fallback footnote is kept, the C-4 sentence is revised by R-9 instead); finding 1 (R-1 settles it: quality-first is the recommendation everywhere, including the architect's Droid tier and the developer's round-1 effort).

Status: every report is final on disk (sha256 prefixes in `matrix.json` → `sources`); nothing is provisional.

---

## C-1 — The analyst: economy (spec-define's intent lens) versus standard (everyone else's same-shaped role)

**Inconsistency.** Two roles share one evidence shape — medium reasoning, high format precision, a mechanically validated digest, a free re-spawn on a malformed one, one spawn per run — and received opposite steps. spec-define's analyst (intent lens) got **economy / medium**, a stated deviation from heuristic 2 justified by heuristic 3; spec-build's developer (round 1) got **standard / medium** from an analyst who left heuristic 3's permission untaken. The spec-discover stage 2a row (the "researcher" class) kept standard; spec-design's research lens moved to standard as "a deviation from D-012".

**Rows.** spec-define / analyst / intent lens; spec-design / analyst / research lens and constitution lens; spec-discover / orchestrator / stage 2a; compared with spec-build / developer / round 1.

**Rule (critic's wording kept).** Heuristic 3's one-step-cheaper permission is spent only where a check or a gate covers the role's *substantive* output. A schema that validates the digest's shape does not qualify when the role's one judgement has a silent miss — for the intent lens the fact-versus-decision sort (a gap mis-sorted as "already handled" never reaches the grill, and spec-design's tech lens takes the evidence verbatim, spec-design D-065); for the research lens there is no mechanical mitigation at all and the digest is never held (spec-design D-086). Where every output passes a human gate that reads it, the permission holds on its own terms — the constitution lens is that case. The move is a re-judgment of the analyst's primary, not a calibration; its reason is the mirror image of the build row's (critic finding 9), which is why the report states both reasons in the row's own terms.

**Changes rows.** Yes. spec-define / analyst (intent lens): balanced `economy / medium` → **`standard / medium`**; quality-first `standard / medium`; cost-first `economy / medium` (R-8). The spec-design constitution-lens row keeps its `economy / medium` as a lens-only reading — under C-2 it cannot become the brief's step.

## C-2 — One brief, one step: an archetype's step is the maximum over its lenses or modes

**Inconsistency.** Analysts priced lenses separately without saying which lens sets the shared brief's line.

**Rows.** analyst (3 lenses, 2 reports); auditor (contract mode in spec-design, implementation-diff mode in spec-build); architect (tech, plan, merged tech+plan, tasks); integrator (pr-text, threads); panelist (visionary, cynic, minimalist); developer (rounds 1–4); the spec-review quality brief (lens, triage, crosslens, final assessment — R-10).

**Rule.** A per-lens tier is inexpressible because one frontmatter serves every lens of the archetype (spec-design D-036 records that the per-lens tier was given up for one frontmatter per archetype; spec-discover D-007 one panelist archetype), so the archetype's step and quality-first variant are those of its heaviest lens or mode; a lighter lens runs a step stronger than it needs and the report says so. The per-lens split itself is a machinery gap (§ 4), not a recommendation. The spec-review quality brief's line is its heaviest job — triage per lens and the final assessment — not the lens alone (R-10).

**Changes rows.** No cell moves on its own account; it settles the archetype-level answers used in § 1: analyst = standard (intent and research), auditor = step-up (both modes), integrator = step-up (threads), architect = standard / high (merged tech+plan and tech, R-5), quality brief = step-up / high under quality-first and standard / high balanced (triage and the final assessment). It also withdraws the panelist's Cynic-only variant under C-5.

## C-3 — Orchestrator steps: the effort ladder (critic's revision applied)

**Inconsistency checked.** None once the classes are sharpened so the ladder classifies its own rows (critic finding 7).

| work class | effort | example rows (skill) |
|---|---|---|
| relay a script verdict, stop and wait, name the next command, set a header, or dispatch a route the engine or a digest already names | low | run-budget stop (build); handoff to spec-design (define); collect, preflight, verify (release); preflight and status, owner rulings, re-pointing (ship); wave dispatch, verify triage (design); stage 2b panel dispatch (discover); stage dispatch, presenting the merge recommendation (review) |
| dispatch a route the orchestrator rules on, compose a structured ask, author a record from a script's output, or render digests into comparable cells | medium | execute wave dispatch + re-brief round, fix-cap adjudication (build: spec-build D-043 types, D-### rulings); stage 3 trade-off matrix (discover); CI read and triage, fix-round dispatch (ship); research-gate decision (design); intake + gate, fix-round dispatch (review) |
| facilitation that weighs or authors (not one that relays proposals for a human to accept), cross-document synthesis, root-cause diagnosis | high | grilling rounds, authoring intent.md (define); stages 4 and 5 (discover); draft spec.md (design); the delivery pass, Mode: fast inline implementation (build) |
| heuristic-4 floor on an outward or irreversible step | medium, whatever the reasoning — in every column (R-4) | tick/C1/C2 (build); push (ship); cut and publish (release); approve-gate presentation (design) |

**Rule.** The ladder above. A conditional effort is reported with its condition and never lowered early; the floor binds the cost-first column too (R-4: push, cut and publish are standard / medium, never standard / low).

**Changes rows.** R-4 moves three cost-first cells (spec-ship push, spec-release cut and publish) from `standard / low` to `standard / medium`.

## C-4 — Orchestrator rows and the session (revised by R-9)

**Inconsistency.** Orchestrator rows carry per-step efforts that no harness can set per step, and five of them carry a step-up quality-first variant (spec-define grilling and authoring, spec-design draft spec.md, spec-ship PR draft, spec-release version-bump proposal — the critic's count fix), which would mean a step-up session for the whole run.

**Rule (R-9).** An orchestrator step earns `step-up` by the same C-5 test as a role. A skill's SESSION recommendation is the max over its own steps and is advice about which model and effort to run the skill's session on — never a spawn. Consequences: the three rows R-2 raises (spec-define grilling and authoring, spec-design draft spec.md) earn step-up on their own evidence, so under quality-first the owner runs the `/spec-define` and `/spec-design` sessions on the strongest model at max reasoning; balanced stays standard / high for those steps. The two "(thin)" variants (spec-ship PR draft, spec-release version-bump proposal) are dropped by R-3 — reasoning medium, and C-9 does not buy a step-up without high effort. One effort setting serves every step of a session, so cost-first does not lower a session's effort below the balanced maximum. Where a harness cannot spawn and a role runs inline (spec-ship SKILL.md:162-163, spec-release SKILL.md:87), the role's step and effort are the session's — a step-up role then needs a step-up session.

**Changes rows.** Through R-2 (three quality-first cells → step-up / high) and R-3 (two → standard / medium).

## C-5 — When is a role step-up? (critic's clause revision kept)

**Inconsistency.** Three roles share one rubric shape — reasoning high, blast high, a mechanical check on shape only, a confirm-stage that cannot see an omission — and received different primaries: spec-ship's integrator (threads), spec-release's release-manager and spec-design's auditor (contract mode) at step-up / high; spec-build's auditor (implementation-diff mode) at standard / high with step-up only for auth/persistence/migration diffs.

**Rule.** A role's primary is **step-up / high** iff all four hold: (1) reasoning high; (2) blast high; (3) no mechanical check covers the substantive output (shape-only checks do not count); (4) **no independent adversarial re-reader — a role whose job is to find omissions in this role's output — stands between the role and the user's yes; the user's yes alone never counts** (the critic's wording: a reader of a digest never sees what the digest omits, so the earlier "confirm-stage cannot surface an omission" was true of every role by construction). Heuristic 3's permission does not apply in that case. Under this rule: auditor (both modes — the build mode's step-up rides on C-2, since proofs / mutate / scope stand behind that mode alone; on a per-call harness it may pass the medium tier under cost-first without touching contract mode), integrator (threads sets the archetype), release-manager → step-up. Not earned on their own evidence: the developer's round 1 (dense mechanical coverage at land; the change classes it named already route to the auditor's second review, spec-build `contracts/delivery-pass.md:72-74`), fix rounds 2–3 (the auditor behind them), the architect's tech and merged spawns (check.py, the auditor and the approve gate — a quality-first variant only), the Cynic (blast medium), the review confirmer / verifier / fixer (R-13). The developer's round 4 is step-up by the kit's own escalation (spec-build D-051), not by this rule.

**Changes rows.** Yes. spec-build / auditor (implementation-diff review): balanced `standard / high` → **`step-up / high`**; cost-first → `standard / high` (C-9); quality-first `step-up / high`. spec-build / developer (round 1): quality-first trimmed to `standard / high`, the analyst's conditional offer recorded in `matrix.json`. spec-discover / panelist (cynic): quality-first variant withdrawn. spec-design / auditor (contract mode and the implementation-diff coupling row), spec-ship / integrator (threads), spec-release / release-manager: confirmed. **R-11 extends the rule to the spec-review lenses:** a lens MISS is silent — triage and the confirmer only ever see reported findings — so both `correctness` and `security` meet the test: quality-first step-up / high for both; balanced and cost-first per the analyst's own variants, never below standard (format precision is high).

**Dissent on record (R-2 over the critic).** For draft spec.md an independent re-reader does exist — the auditor's contract review — so under clause (4) as worded the row would not earn step-up. R-2 rules that it does, on the blast evidence (the contract every later doc and task derives from; at Tier: tiny the authoring nodes are SKIPped and the contract-review section is waived, spec-design `references/sizing.md`), and the ruling wins. The two spec-define rows meet even the stricter clause: nothing re-reads a question never asked (spec-define D-022).

## C-6 — Confidence vocabulary

**Rule.** Coarse level from the first word; `medium-high` coarsens down to `medium`; the raw string is kept and shown after `raw:`. The level scores the recommendation's fit to the evidence; implementability is a machinery point (§ 4), not a confidence discount. **Changes rows.** None.

## C-7 — Rows that ride a parent spawn or name a unit that does not exist

**Rule.** `rides_parent` rows and `no_unit` rows are excluded from every role table and counted in the row totals; they stay in `matrix.json` and Appendix C. An "alone" hint is not a recommendation. **Changes rows.** None.

## C-8 — "Today" vocabulary and bare cells

**Rule.** `sonnet` → economy; `inherit` or the session → standard; an effort of none / n/a → `—`. Every recommendation cell is a bare ladder value: `(today)` reads `(= today's step)` and is dropped from the cell (critic finding 11); `brief's model` reads economy; `standard / medium at most` reads standard / medium; `(spec-build's call)` and `(no deltas exist here)` move to the row's rationale. **Changes rows.** Presentation only (five cells).

## C-9 — Effort follows the reasoning class; heuristic 3 never lowers a high-reasoning unit's effort

**Rule.** Effort = low for extraction, transcription and relaying; medium for structured analysis or authoring in a fixed method; high for open-ended design, adversarial review, root-cause diagnosis, threat modelling and cross-document synthesis — with the heuristic-4 floor at medium. Heuristic 3's permission is spent on the step or on nothing; it does not lower the effort of a high-reasoning unit. The rule extends to the cost-first cells of medium-reasoning rows (critic finding 8): the intent and constitution lenses take `economy / medium`, not `economy / low` (R-8).

**Changes rows.** Through C-5 (the build auditor's cost-first effort) and R-8.

---

## The orchestrator's rulings R-1 … R-13, in plain words

- **R-1** Quality-first is the recommendation everywhere — the role table, the "what changes" list, the Droid reading rule and every per-skill table; balanced and cost-first are alternates shown beside it.
- **R-2** Blast is high on the grilling, authoring-intent and draft-spec.md rows (spec-define D-022: a privilege question unasked at intake costs "a re-draft of every document"); they meet C-5 and earn step-up under quality-first. So under quality-first the `/spec-define` and `/spec-design` sessions run on the strongest model at max reasoning (on Droid: the heavy tier); balanced stays standard / high.
- **R-3** The "step-up / medium (thin)" quality-first variants on spec-ship's PR draft and spec-release's version-bump proposal are dropped: quality-first = standard / medium.
- **R-4** Cost-first for spec-ship's push and spec-release's cut and publish is standard / medium — the heuristic-4 floor, never low.
- **R-5** Architect brief: quality-first = balanced = standard / high (the merged tech+plan spawn and the tech lens); cost-first = standard / medium (the tech lens's own cost-first; the merged spawn cannot drop below it). On Droid: heavy under quality-first and balanced.
- **R-6** Developer: quality-first standard / high (rounds 1–3), step-up / high (round 4); balanced standard / medium (round 1), standard / high (rounds 2–3), step-up / high (round 4); cost-first economy / medium (round 1), economy / high (rounds 2–3); round 4 is the kit's own step in every column.
- **R-7** The missing orchestrator row — spec-build `Mode: fast`, the session implements the tasks itself — is added at standard / high, its scores carried from the developer's round-1 row (the brief the session follows, spec-build SKILL.md:159-161) and its step and effort from the spec-design boundary row (which defers here and prices the header decision at standard · high) and spec-design D-066's recorded cost.
- **R-8** Panelists: cost-first "— (economy barred)" for all three (format precision high). Analyst · intent lens cost-first effort medium, not low; analyst · constitution lens cost-first economy / medium (its step stays today's).
- **R-9** C-4 becomes: "An orchestrator step earns `step-up` by the same C-5 test as a role. A skill's SESSION recommendation is the max over its own steps and is advice about which model and effort to run the skill's session on — never a spawn." The critic's C-3 revision is applied as written; the critic's wording for C-1, C-5, C-8, C-9 is kept.
- **R-10** spec-review spawns are attributed to the brief that runs them: per-lens triage, crosslens and the final assessment are spawns on the quality brief (spec-review `contracts/run-sequence.md:119` — "Triage editor, final assessor | `spec-review-quality` (read-only), with `systems.triage` ahead of the ask"; the analyst cited :105, corrected), so they are rows of the `quality` role (lens / triage / crosslens / final assessment) and the brief's step and effort are its heaviest job (C-2). The orchestrator keeps intake + mechanical gate, stage dispatch / handshakes / telemetry, presenting the merge recommendation, and fix-round dispatch + re-verification.
- **R-11** Both `correctness` and `security` meet C-5 (a lens miss is silent): quality-first step-up / high for both; balanced and cost-first per the analyst's own variants, never below standard.
- **R-12** Scout fact (recorded): the map does not scope what the lenses read — `_review_ask` writes the diff to a file and names it as step 1 (spec-review `scripts/review_orchestrator.py:2054-2057`), `_scout_block` returns nothing when no map exists (:1992-1995) and otherwise rides as "context to start from; verify against the code, never cite it as evidence" (:1997-1998); `contracts/panel.md:131-134` says the same. Quality-first therefore stays economy / medium.
- **R-13** Confirmer standard / medium, verifier standard / high, fixer standard / high as analysed — coherent with R-11: a step-up lens feeding a standard confirmer is fine, because the confirmer judges one finding and under-confirming floors to a human (§ 3).

---

## Normalization rules applied by `merge.py` (not rulings)

- Step: the first ladder word in `recommended_model_step` (`frontier`, `step up`, `step-up` all read as step-up); the remainder is kept as `variants`. A value starting with n/a that says "rides" is a rides-parent step; any other n/a is a non-existent unit.
- Effort: the first effort word; null on rides-parent and non-existent rows.
- Downstream check: the analyst's leading word is the label (`mechanical`, `human-gate`, `both`, `none`); a second family counts only when it sits in the label segment before any `:` explanation; a negated phrase ("no mechanical check", "not mechanical") is removed first.
- Cells: the § 3 table's cell wins (middle dots read as `/`, `frontier` as `step-up`, `(today)` as `(= today's step)`); an empty balanced cell is filled from the JSON recommendation; a bold cell (the analyst's "changes vs today" mark) is kept bold; quality-first and cost-first come from the § 3 table, else the `Cost-first:` / `Quality-first:` phrase in the § 2 Recommended prose, else empty — never invented. An empty quality-first cell shows the balanced value (R-1).
- Evidence: a cited path:line is corrected by `evidence_fixes` and the quote kept — the critic's two wrong files and small offsets, the verifier's corrections, and the spec-review report's line numbers (which ran from 21 lines early to 126 lines late against HEAD `66610a0`; every quote exists in the cited file).
