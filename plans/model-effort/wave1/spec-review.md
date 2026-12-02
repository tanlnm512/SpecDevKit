# spec-review — task inventory and model/effort evidence

All paths below are relative to `skills/spec-review/` unless they start with `tools/` or `rules/`.
`O` = `scripts/review_orchestrator.py`.

## 1. What the skill does and how it spawns

- Stage 1 — mechanical gate: `scripts/gate.sh` (code, no model) runs the repo's own checks + built-in hygiene; a red gate ends a fresh review. The orchestrator session only reads the rows and decides stop/continue.
- Stage 1.5 — one read-only **scout** spawn returns a bounded map (modules / conventions / riskAreas). It rides the reviewer and final asks as context; triage, confirmers and the fixer never see it (panel.md:129-131).
- Stage 2 — three lens spawns in parallel (**correctness**, **security**, **quality**; fast mode: ONE **general** reviewer, self-checked only), each a fresh spawn over brief body + `protocol/panel-protocol.md` + lens system text + ask naming the diff file.
- Stage 2b — triage per lens (3 spawns on the **quality** brief with `systems.triage` ahead), then crosslens dedupe (1 spawn), then **one confirmer spawn per kept finding** (intent- and map-blind; sees finding JSON + a hunk file for the one path + repo).
- Stage 3 — final assessment (1 spawn on the **quality** brief): risk, testGaps, residualRisks, verdict; on fix runs also the `merge | fix-first | human` claim, which `O report --kind fix` floors mechanically (D-021).
- Stage 4 (optional) — per round: fix-snapshot (code) → **fixer** spawn (only writer) → fix-check (code) → gate re-run (code) → one **verifier** spawn per tracked finding → one fresh-eyes **fix-review** spawn (a lens brief, `systems.fix_review` ahead) → loop; then loop-final assessment.
- Payload shape: every reader gets its diff/hunk as a FILE under `<run_dir>/reader-files/` (no shell, D-028); every reply must open with `tools: …`, checked by `O handshake` against the brief's `tools:` line (D-029/D-031).
- Spawns per full run (no fix): 1 scout + 3 lenses + 3 triage + 1 crosslens + N confirmers + 1 final = 9 + N. With 2 fix rounds: + 2 fixer + ~2N verifiers + 2 fix-review + 1 loop-final.

## 2. Units

### orchestrator — intake + mechanical gate

- **What it does**: resolves the target (diff/branch/pr/project) through `O scope --include-gate`, reads `gate.rows`, and decides stop/continue/ask; on `repo_checks: 0` it must find the documented check command or report "no repo checks detected".
- **Inputs/payload**: SKILL.md + `contracts/run-sequence.md` + the oracle's JSON; no spawned payload.
- **Output contract**: a stop with the failing rows as findings, or a go; the `gate_line` the asks carry.
- **Current model/effort**: session model (`inherit`), no effort line (the orchestrator has no brief).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low-medium | low (oracle emits the rows) | low | low | medium (a wrong "green" reads clean) | mechanical (`O scope` returns `gate.green`, `repo_checks`; pr-mode `gate_deferred` forces a user go-ahead) | none | 0 (inline) |

- Evidence:
  - SKILL.md:69 — "It prints a JSON array — one `{name, source, status, exit_code, tail}` per check"
  - SKILL.md:78 — "No `repo` row is NOT a green light, whatever the built-in rows say: ask the repo for its documented check command"
  - contracts/run-sequence.md:139 — "`repo_checks: 0` → find and run the documented check command (README, CI config, AGENTS.md)"
  - gates/recommendation.md:9 — "Gate red (any detected check failed) — fresh review | Review stops; failing checks are the findings; reviewers are not spent"
- **Recommended step + effort**: standard · medium (cost-first: low).
- **Rationale**: the gate is code; the session's only judgement is the "no repo check detected" recovery (a small repo search) and the stop/continue reading. Not parser-exact, mechanically checked, but a misread red gate green-washes the whole run, so not economy.
- **Confidence**: high.
- **Open questions**: none material.

### orchestrator — stage dispatch, handshakes, checkpointing, telemetry

- **What it does**: `O run-init`, `O systems`, `O ask` (batched wave), `O handshake`/`O findings-parse` on every reply, `O run-save` after every stage, `O id-next`; telemetry is fire-and-forget inside `O report`.
- **Inputs/payload**: ctx JSON keys per ask kind (run-sequence.md:71-93).
- **Output contract**: checkpoints under `.spec-review/runs/`; a refused handshake is re-spawned (three tries), never a finding or a round.
- **Current model/effort**: session model, none.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low | low (oracle renders and parses) | low | low | low (a skipped handshake is refused in code) | mechanical (`_check_tools_report`, `run-resume`) | none (resume replaces it) | 0 |

- Evidence:
  - scripts/review_orchestrator.py:2320 — `cmd_systems` returns `lenses`, `general`, `triage`, `fixer`, `fix_review`, `scout` and each judge brief's body in one call
  - scripts/review_orchestrator.py:2350 — "# One probe renders a whole wave of asks, with no extra round trips per agent."
  - scripts/review_orchestrator.py:855 — "a failed call, never a finding or a round: run the same stage again on a type or harness that holds them"
  - scripts/review_orchestrator.py:1408 — "# fire-and-forget local telemetry (see scripts/telemetry.py)"
- **Recommended step + effort**: standard · low.
- **Rationale**: transcription and sequencing inside a fixed method; every consequential step (handshake, parse, floor, checkpoint) is enforced by the oracle in code. No reason to spend effort here; no way to go economy while the session model is one step for the whole run.
- **Confidence**: high.
- **Open questions**: none.

### orchestrator — triage (per lens) and crosslens

- **What it does**: on the **quality** brief with `TRIAGE_SYSTEM` ahead, keeps or drops raw findings per lens (bar: real, introduced, actionable; drop duplicates/style/speculation/pre-existing with a one-line reason), then one crosslens pass that drops only duplicates.
- **Inputs/payload**: ctx `findings` (one lens's raw list) or `kept` (all lenses), `intent` (per-lens only), `base`; no scout map.
- **Output contract**: kept list + dropped `{where, what, reason}` rendered in the report under "Dropped at triage".
- **Current model/effort**: `model: inherit` (via the quality brief), no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium-high (judging the flagging bar on another reader's claim) | medium (kept/dropped lists the session carries; reasons one line) | medium (N findings + the diff file available) | low-medium (may open the diff) | medium (a wrong DROP is final and only visible as a one-line reason; a wrong keep costs one confirmer spawn) | none for drops; confirm-stage for keeps | confirm-stage (keeps only) | 4 (3 per-lens + 1 crosslens) |

- Evidence:
  - scripts/review_orchestrator.py:1825 — "You are stingy but never suppress a real defect to keep the count down."
  - scripts/review_orchestrator.py:2123 — "Drop a finding ONLY if it duplicates another kept finding … Never drop anything else here; per-lens triage already enforced the flagging bar."
  - decisions/002-independent-confirmation.md:12 — "independence is the only cheap false-positive filter that does not also suppress real defects."
  - contracts/run-sequence.md:105 — "Triage editor, final assessor | `spec-review-quality` (read-only), with `systems.triage` ahead of the ask | `quality`"
- **Recommended step + effort**: standard · high (cost-first: standard · medium).
- **Rationale**: precision side of the split. Over-keeping is cheap (the confirmer filters); over-dropping is silent — nothing downstream re-reads dropped findings, so the per-lens triage is the one place a lens finding dies without a second reader. Because the crosslens pass is dedupe-only, effort there can be medium; the per-lens pass deserves high.
- **Confidence**: medium-high.
- **Open questions**: should crosslens (dedupe-only) be spawned on a cheaper step than per-lens triage? Today both ride the quality brief; the kit has no per-ask model override except the Task call's complexity.

### orchestrator — synthesis + merge recommendation (final / loop-final)

- **What it does**: on the **quality** brief, reads the diff-with-fixes, the test files, the summary of confirmed/unconfirmed findings, the gate line, intent and the scout map; emits risk, testGaps, residualRisks, a 2-3 sentence verdict, and on fix runs the `merge | fix-first | human` claim.
- **Inputs/payload**: ctx `summary`, `gate_line`, `untracked`, `intent`, `scout_map`, `tracked[]`, `rounds_used`, `changed_paths`; the diff file (with fixes) or the target files.
- **Output contract**: `assessment {verdict, testGaps, residualRisks}` + `conclusion`; the oracle rejects a conclusion below the derived floor and fills an absent one.
- **Current model/effort**: `model: inherit` (quality brief), no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high (cross-document synthesis: findings + gate + tests + intent + map) | medium (free text fields; one enum claim) | high | medium (diff + test files) | high (a `merge` recommendation) | both: mechanical floor (`derive_conclusion`, D-021) and human-gate (stop ask; commit is the user's) | mechanical floor (cannot claim below state; may escalate) | 1 (+1 per fix run) |

- Evidence:
  - scripts/review_orchestrator.py:2175 — "read the test files before claiming a test gap … risk … testGaps … residualRisks … verdict … recommendation: merge | fix-first | human"
  - scripts/review_orchestrator.py:959 — `derive_conclusion`: "`human` while … unconfirmed findings … remain, `fix-first` while ordinary findings or gate failures persist, else `merge`"
  - scripts/review_orchestrator.py:1317 — "a claim may escalate to fix-first or human, never below the state the report itself shows"
  - gates/recommendation.md:67 — "The assessor's recommendation is a claim the oracle checks, not a judgment it trusts"
- **Recommended step + effort**: standard · high (quality-first: step-up · high).
- **Rationale**: the recommendation is the run's one outward-facing judgement, and the floor only prevents descending, never an unjustified `merge` when the state happens to compute `merge`. High effort for the synthesis; standard step because every input to `merge` (fixed/withdrawn findings, green gate, empty fix-review) was produced by earlier independent stages — the assessor adds framing, not fresh detection. Quality-first step-up is defensible; evidence for it is thin.
- **Confidence**: medium-high.
- **Open questions**: is the final assessor's `risk` read by anything downstream (backlog offer only), or purely human-facing?

### orchestrator — fix-round dispatch and re-verification

- **What it does**: per round: `O fix-snapshot` → fixer spawn → `O fix-check` (HEAD/stash guard, `test_hunks`) → `O gate` → one verify ask per tracked finding → fix-review ask → next; `skipped`/`outOfScope` burn no round.
- **Inputs/payload**: ctx `unresolved`, `gate_feedback` (round ≥ 2), `tracked` (one item), `test_hunks`, `paths`.
- **Output contract**: per-finding fix status in `KNOWN_FIX`; unknown status is a `report` error.
- **Current model/effort**: session model, none.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low-medium (sequencing; interpreting verifier verdicts) | low | medium | low | medium (a mis-set status changes the floor) | mechanical (`fix-check`, `O gate`, `derive_conclusion`, unknown-status error) | fix-rounds | 0 |

- Evidence:
  - scripts/review_orchestrator.py:1307 — "unknown fix status … — one of: …" → `status: error`
  - contracts/run-sequence.md:21 — "`O fix-snapshot` before each fixer turn; `O fix-check --head H --stash-count N --tree T` after it | error `fixer-moved-head` / `fixer-touched-stash` → abort the loop"
  - rules/agent-limits.md (injected at agents/spec-review-fixer.md:163) — "**Fix rounds: bounded, default 2** (a repo may tune `fix_rounds`)."
- **Recommended step + effort**: standard · medium.
- **Rationale**: the loop's safety is code (guard, gate, floor); the session's work is bookkeeping over N verifier replies. Medium rather than low because round ≥ 2 asks must fold gate tails and verifier notes into the fixer ask without dropping a finding.
- **Confidence**: high.
- **Open questions**: none.

### scout — preflight map

- **What it does**: read-only map of `modules` (≤8, two hops), `conventions` (≤6, AGENTS.md/CLAUDE.md folded in), `riskAreas` (≤6); reports a map, never findings.
- **Inputs/payload**: brief body + `SCOUT_SYSTEM` + ask naming up to 40 target files, the repo path and an inventory block; no diff required.
- **Output contract**: a map object; a failed scout degrades to the raw target under `notCovered`.
- **Current model/effort**: `model: inherit`, no effort line (agents/spec-review-scout.md:11).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium (structured mapping with judgement on what matters) | medium (three bounded lists the reviewers read as prose) | medium (repo files it opens, not the diff) | high (whole repo within two hops) | low-medium (a wrong convention steers the quality lens's design-fit calls; a missed risk area is not a missed finding — lenses must still evidence) | none in code; reviewers treat it as context; confirmers never see it | degrade-to-raw-target on failure | 1 (0 on fix_from) |

- Evidence:
  - agents/spec-review-scout.md:8 — "Read-only and bounded; reports a map, never findings."
  - agents/spec-review-scout.md:42 — "name, path, one-line role each, staying within two hops of the target."
  - contracts/panel.md:129-131 — "triage, confirmers and the fixer do not receive it … A failed scout degrades to the raw target with a `notCovered` line; it never stops the run."
  - decisions/008-preflight-scout.md:16 — "a scout that editorializes defects would launder unverified findings past triage and confirmation — so the map carries no findings and confirmers never see it"
  - scripts/review_orchestrator.py:1843 — "a map entry is context to verify, not evidence to cite."
- **Recommended step + effort**: economy · medium (quality-first: standard · medium).
- **Rationale**: the clearest recall-biased, filtered unit in the skill — nothing it says becomes evidence, the consumers are told to verify, and failure degrades rather than stops. A cheap model's plausible failure mode (a guessed or generic convention) costs the lenses some orientation, not a verdict. Thin evidence: no eval isolates the scout's contribution, so quality-first keeps it standard.
- **Confidence**: medium.
- **Open questions**: does a `sonnet`-tier scout reliably produce a VALID map object at all on a 30+ file project (the case D-008 says needs it most)? Needs one recorded run before going economy.

### correctness — lens

- **What it does**: reads the full diff file + untracked files, opens surrounding files and call sites; reports only defects a reasonable author would fix (logic, edge cases, error handling, concurrency, caller/callee contracts).
- **Inputs/payload**: brief + panel-protocol + lens system (`LENSES[0]`) + ask naming the diff file (paged when over cap), scout map, gate line, intent.
- **Output contract**: findings list `{where, what, evidence, severity, impact}`, first line `tools: …`; parsed by `O findings-parse` (JSON or markdown; a bad severity falls back to `medium`).
- **Current model/effort**: `model: inherit`, no effort line (agents/spec-review-correctness.md:12).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high (adversarial judgement, root-cause reading of logic/concurrency) | high (ids/severity/evidence grammar; a malformed item is dropped by `normalize_findings`) | high (whole diff, possibly paged; opened neighbours) | medium (diff + call sites) | high for a MISS (silent — a defect nobody reports is never re-checked; fix-review only scans fix paths); low-medium for an over-report (triage + confirmer filter) | confirm-stage (keeps) | confirm-stage (over-reporting only) | 3 (1 per lens; ×parts in project mode; 1 in fast mode) |

- Evidence:
  - agents/spec-review-correctness.md:41 — "do not stop at the first issue … Open the surrounding files for context wherever the target alone is ambiguous; check call sites when a defect depends on them."
  - scripts/review_orchestrator.py:1785 — "You read whole diffs, follow call sites, and report only defects a reasonable author would fix"
  - scripts/review_orchestrator.py:783 — `"severity": it.get("severity") if it.get("severity") in SEV_RANK else "medium"` (format tolerance: a bad severity is corrected, not refused)
  - decisions/007-precision-over-recall.md:17 — "a findings cap hides the sixth real defect"
  - contracts/run-sequence.md:113 — "`full`: the three lens spawns, per-lens triage, cross-lens pass, one independent confirmer per kept finding."
- **Recommended step + effort**: standard · high (quality-first: step-up · high).
- **Rationale**: heuristic 1's silent-miss case applies exactly — over-reporting is filtered twice (triage, confirm), but a missed race or off-by-one is final. The prior monolith split already put the reviewer on the full model (D-012), and `inherit` IS that model; the latest recorded eval (2026-10-05-e2, C1-C4 pass on the seeded target) shows `inherit` clears the bar on a small change. Evidence at scale is thin, so quality-first may step up; this is the one lens where I would spend it first alongside security.
- **Confidence**: medium-high.
- **Open questions**: fast mode runs ONE general reviewer (all three lenses, self-checked, no confirmer) — its miss is doubly silent; should `fast` be the first place a step-up is tried rather than `full`?

### security — lens

- **What it does**: identifies entry points in the target, follows each untrusted value to every sink (within the target and at call sites), reports only demonstrable vulnerabilities with a reachable path.
- **Inputs/payload**: same as correctness with `LENSES[1]` and the security rubric (six sides).
- **Output contract**: same findings grammar; "a demonstrable vulnerability is at least medium; exploitable with real impact is high".
- **Current model/effort**: `model: inherit`, no effort line (agents/spec-review-security.md:14).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high (threat modelling, entry→transform→sink tracing) | high (same grammar) | high | high (sinks live outside the diff; call sites, helpers, config) | high for a MISS (silent; an unreported injection reaches the user as a clean report); low for over-report (must show a path or it is speculation; then triage + confirm) | confirm-stage (keeps) | confirm-stage (over-reporting only) | 3 (×parts in project mode; 1 in fast mode) |

- Evidence:
  - agents/spec-review-security.md:44 — "follow each untrusted value to every sink it can reach — within the target and at the call sites it depends on."
  - agents/spec-review-security.md:47 — "A vulnerability you cannot show a reachable path for is speculation — do not report it."
  - scripts/review_orchestrator.py:1791 — "You read whole diffs and trace untrusted data from where it enters to where it is used."
  - protocol/panel-protocol.md:31 — "high = data loss, crash, wrong result, or security compromise."
- **Recommended step + effort**: step-up · high (cost-first: standard · high).
- **Rationale**: same recall/precision shape as correctness, with the widest exploration (sits outside the diff), the highest cost of a miss, and the brief's own path-or-silence rule that already suppresses cheap-model noise. Thin direct evidence (the seeded eval has two security rows, both found on `inherit`), so the step-up is a quality-first lean, stated as such; it is the lens where a miss is least recoverable.
- **Confidence**: medium.
- **Open questions**: does the session model +1 exist on the owner's GLM plan, and does the runner honour `<model>+1` for a Task call (HARNESS-FACTS has no recorded run of it)?

### quality — lens (design fit, smells, tests)

- **What it does**: judges complexity, over-engineering, naming, doc drift, design fit against the surrounding code and a labelled Fowler baseline, and test coverage / tests that cannot fail; reads test files before claiming a gap.
- **Inputs/payload**: same as correctness with `LENSES[2]`, the 12-smell baseline and the scout map (the map's `conventions` are exactly what design fit is judged against).
- **Output contract**: same findings grammar; smells must be reported as "possible <smell name>".
- **Current model/effort**: `model: inherit`, no effort line (agents/spec-review-quality.md:14). The same brief also serves triage and the final assessment (separate units above).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium-high (judgement calls inside a fixed baseline) | high (same grammar + the "possible <smell>" label) | high (diff + changed files + test files) | medium-high | medium (missed test gap surfaces in testGaps; a missed smell is a judgement call the repo may override) | confirm-stage + triage (keeps) | confirm-stage | 3 (×parts; 1 in fast mode) |

- Evidence:
  - agents/spec-review-quality.md:44 — "then open the changed files … Quality calls need the surrounding context the target alone hides."
  - agents/spec-review-quality.md:48 — "read the test files before claiming a gap, and read the assertions before trusting a test."
  - agents/spec-review-quality.md:112 — "**Always a judgement call**: report a smell as "possible <smell name>", never a hard violation"
  - evals/results/2026-10-05-e2.md:11 — "the exact criterion that failed 2026-10-04 (then low vs medium floor) now passes under the calibrated quality brief"
- **Recommended step + effort**: standard · medium (cost-first: standard · medium; quality-first: standard · high).
- **Rationale**: the most method-bound lens — the rubric enumerates what to look for and the repo overrides — and the one whose misses are lowest-cost. Its precision risk (over-flagged smells) is what triage and confirmation exist to absorb, so recall can be bought with effort rather than a model step. The recorded eval shows the brief text, not the tier, was what moved the one criterion that failed.
- **Confidence**: medium-high.
- **Open questions**: is "tests that cannot fail" detection (tautologies, recomputed expected values) cheap-tier safe, or should that side be split to the correctness lens?

### confirmer — independent confirmation (one finding)

- **What it does**: given ONE kept finding, re-derives it from the code alone: cited lines exist, the claim holds, and on a change the change introduced it (hunk file for the one path; empty hunk ⇒ `unconfirmed`). Answers `verified` or `unconfirmed`; never drops.
- **Inputs/payload**: confirmer brief body (its own system prompt) + ask carrying the finding JSON, repo block, the hunk file path, the untracked list. Never the scout map, the intent or another lens's findings.
- **Output contract**: one verdict word + one sentence; a failed call is `blocked`, never a verdict.
- **Current model/effort**: `model: inherit`, no effort line (agents/spec-review-confirmer.md:14).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium-high (same depth as the lens claim it checks: "does this hold?") | high (one enum verdict read by the session) | low-medium (one finding + one file + maybe a call site) | low | high on a false `verified` (sends the fixer to change code); low on a false `unconfirmed` (labelled, floors to `human`, the user adjudicates) | fix-rounds (fixer may `skip` with a reason → verifier rules) + human-gate on `unconfirmed` | fix-rounds | N (one per kept finding; 0 in fast mode) |

- Evidence:
  - agents/spec-review-confirmer.md:29 — "A reviewer kept one finding; you re-derive it from the code alone"
  - agents/spec-review-confirmer.md:9 — "a finding is never dropped for failing."
  - scripts/review_orchestrator.py:2141 — "The hunk file … is EMPTY: the change does not touch … so the finding predates the change — answer unconfirmed."
  - decisions/002-independent-confirmation.md:12 — "independence is the only cheap false-positive filter that does not also suppress real defects."
  - scripts/review_orchestrator.py:959 — any unresolved `unconfirmed` finding derives `human` (the safe failure direction)
- **Recommended step + effort**: standard · medium (quality-first: standard · high).
- **Rationale**: asymmetric. A weak confirmer that under-confirms only produces `unconfirmed` labels and a `human` floor (noisy, safe); a weak confirmer that is SUGGESTIBLE — agreeing with a plausible-sounding finding — sends the fixer into the code, which is the one path heuristic 3 does not make cheap. The confirmer must be at least the lens's peer in reasoning to be a real filter, so not economy; narrow scope argues against high effort by default.
- **Confidence**: medium-high.
- **Open questions**: if a lens moves to step-up, must its confirmer move too (a confirmer weaker than the author it checks tends to defer)? No recorded evidence either way.

### verifier — rules on a fix (one finding per round)

- **What it does**: in the CURRENT working tree (no before-diff, no shell), rules `fixed | unfixed | worse` on an attempted fix, and `rejected-valid | rejected-invalid` on a skip; checks listed test hunks for weakened tests; an unruled skip leaves the finding standing.
- **Inputs/payload**: verifier brief body + ask carrying the finding (id, where, what, severity, lens), the author's notes, `test_hunks`, repo block. Never the scout map or intent.
- **Output contract**: one verdict + note; `fixed`/`rejected-valid` resolve a finding and feed the `merge` floor.
- **Current model/effort**: `model: inherit`, no effort line (agents/spec-review-verifier.md:12).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium-high (soundness + minimality from the location alone; adjudicating a skip reason) | high (one of five enum verdicts, each with a distinct floor effect) | low-medium (one location + callers + test hunks) | low | high on a false `fixed` (counts as resolved → `merge`; silent: nothing re-opens it); low on a false `unfixed` (costs a round) | mechanical: `O gate` re-run, fresh-eyes fix-review on the touched paths, `derive_conclusion`, human commit | fix-rounds (bounded 2) | ~N per round (0 on review-only) |

- Evidence:
  - agents/spec-review-verifier.md:67 — "the code before the fix is not yours to diff — so judge `minimal` from the location itself"
  - agents/spec-review-verifier.md:60 — "A fix that deletes, loosens or skips a test to make a finding go away is not a fix: `worse`, naming the weakened test."
  - agents/spec-review-verifier.md:56 — "Rule on the reason against the code: `rejected-valid` when it holds, `rejected-invalid` when it does not."
  - scripts/review_orchestrator.py:2231 — "Answer fixed only if the defect itself is resolved — cosmetic proximity is not a fix."
  - gates/recommendation.md:24 — "merge — every carried finding resolved (`fixed`, or `rejected-valid` …)"
- **Recommended step + effort**: standard · high (cost-first: standard · medium).
- **Rationale**: the verifier's `fixed` is a terminal judgement — it is what makes `merge` reachable, and only the gate (which cannot see semantic fixes) and the fresh-eyes scan (which looks for NEW defects, not unfixed old ones) stand behind it. High effort because "minimal and sound without seeing the before" is the hardest narrow read in the skill; standard step because scope is one location.
- **Confidence**: medium-high.
- **Open questions**: should the verify ask carry the fix hunk file (the oracle already writes per-path hunks for fix-review) so "minimal" is judged against the change rather than from memory of the finding? That is a contract question, not a model one, but it would lower the effort needed.

### fixer — writes the fix (the only writer)

- **What it does**: fixes confirmed findings in the working tree — minimal, repo style, never commits, never weakens a test; may run ONE targeted test file; reports `addressed | skipped (why) | outOfScope | changedPaths | notes`.
- **Inputs/payload**: fixer brief body (with the injected kit-wide § Engineering rules and § Budgets) + `FIXER_SYSTEM` + ask carrying the unresolved findings JSON, repo block with shell, intent, gate feedback on round ≥ 2.
- **Output contract**: four lists + notes; the oracle's `fix-check` aborts the loop if HEAD moved or the stash changed.
- **Current model/effort**: `model: inherit`, no effort line (agents/spec-review-fixer.md:14); `tools: Read, Grep, Glob, Bash, Write, Edit`.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high (designs the fix: root cause, minimal change, which test to pin) | medium (lists the session parses; a misreported `changedPaths` is caught by `fix-check`'s tree hash) | high (location, callers, tests, repo rules, N findings) | medium | high (edits code) but bounded: uncommitted, never HEAD | both: mechanical (`fix-check`, `O gate`, `test_hunks` → verifier) and independent verifier + fresh-eyes review | fix-rounds (bounded, default 2) | 1 per round (≤2 by default; 0 on review-only) |

- Evidence:
  - agents/spec-review-fixer.md:36 — "**Never commit.** Not once, not at the end, not "to tidy up"."
  - agents/spec-review-fixer.md:140 — "Fix exactly what the finding demonstrates — the minimal change that resolves the defect itself."
  - agents/spec-review-fixer.md:143 — "You may run a single targeted test file for code you touch. The repo's full checks re-run the moment you finish"
  - agents/spec-review-fixer.md:50 — "report it `outOfScope` with the needed paths and why — never make that change yourself"
  - agents/spec-review-fixer.md:163 — "**Fix rounds: bounded, default 2**"
- **Recommended step + effort**: standard · high.
- **Rationale**: rule 4 does not fire (nothing outward; fixes stay uncommitted and the commit is the user's), so standard. Effort high: an author turn that must find the sound minimal fix, keep the repo's style, and pin corrected behaviour without weakening a test — the same class of work as the spec-build developer, whom D-012 kept on the full model. Not economy at any posture: a weak fixer burns one of two rounds and its skips cost verifier spawns.
- **Confidence**: high.
- **Open questions**: on a fix_from run the fixer is the only spawn besides verifiers — should the ask carry the previous report's evidence verbatim (it does) and is that enough context for a medium-tier model to skip safely?

## 3. Skill-level summary table

| unit | lens/step | reasoning | precision | blast | downstream check | today (model/effort) | balanced recommendation | cost-first variant | quality-first variant | confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| orchestrator | intake + mechanical gate | low-medium | low | medium | mechanical (`O scope`, `gate.green`) | inherit / — | standard · medium | standard · low | standard · medium | high |
| orchestrator | stage dispatch, handshakes, telemetry | low | low | low | mechanical (`handshake`, `run-save`) | inherit / — | standard · low | — | — | high |
| orchestrator | triage per lens + crosslens | medium-high | medium | medium (drops are final) | confirm-stage (keeps only) | inherit (quality brief) / — | standard · high | standard · medium | step-up · high | medium-high |
| orchestrator | synthesis + merge recommendation | high | medium | high | mechanical floor + human-gate | inherit (quality brief) / — | standard · high | standard · medium | step-up · high | medium-high |
| orchestrator | fix-round dispatch + re-verification | low-medium | low | medium | mechanical (`fix-check`, `O gate`, floor) | inherit / — | standard · medium | standard · low | — | high |
| scout | preflight map | medium | medium | low-medium | none in code; consumers verify; degrades | inherit / — | economy · medium | economy · low | standard · medium | medium |
| correctness | lens | high | high | high (silent miss) | confirm-stage (over-report only) | inherit / — | standard · high | — | step-up · high | medium-high |
| security | lens | high | high | high (silent miss) | confirm-stage (over-report only) | inherit / — | step-up · high | standard · high | — | medium |
| quality | lens | medium-high | high | medium | triage + confirm | inherit / — | standard · medium | — | standard · high | medium-high |
| confirmer | one finding | medium-high | high | high on false `verified` | fix-rounds + human-gate | inherit / — | standard · medium | — | standard · high | medium-high |
| verifier | one fix | medium-high | high | high on false `fixed` | gate + fix-review + floor + human commit | inherit / — | standard · high | standard · medium | — | medium-high |
| fixer | writes the fix | high | medium | high (uncommitted) | mechanical + independent verifier + fresh-eyes | inherit / — | standard · high | — | — | high |

Net effect versus today: one brief drops a step (scout → `sonnet`), one brief rises (security → `<model>+1` on the Task call), the rest stay on `inherit` but gain an `effort:` line. On Factory Droid only the Task call's `complexity` can express a step, and `effort: low` is the only effort value any generated def acts on — see § 5.

## 4. JSON block

```json
[
  {"skill":"spec-review","unit":"orchestrator","lens_or_step":"intake + mechanical gate","what_it_does":"Resolves the target via O scope --include-gate, reads the gate rows, stops on red (except project audit), recovers a repo with no detected check by finding its documented command","current_model":"inherit","current_effort":"none","reasoning_depth":"low-medium","format_precision":"low","context_volume":"low","exploration_breadth":"low","blast_radius":"medium","downstream_verification":"mechanical (O scope gate.green, repo_checks, pr-mode gate_deferred)","self_correction_available":"none","spawns_per_run":"0 (inline)","recommended_model_step":"standard","recommended_effort":"medium","rationale":"The gate is code; the session's judgement is the no-repo-check recovery and the stop/continue reading. A misread red gate green-washes the run, so not economy. Cost-first: effort low.","confidence":"high","evidence":["skills/spec-review/SKILL.md:69 — It prints a JSON array — one {name, source, status, exit_code, tail} per check","skills/spec-review/SKILL.md:78 — No `repo` row is NOT a green light, whatever the built-in rows say","skills/spec-review/gates/recommendation.md:9 — Gate red (any detected check failed) — fresh review | Review stops; failing checks are the findings"]},
  {"skill":"spec-review","unit":"orchestrator","lens_or_step":"stage dispatch, handshakes, checkpointing, telemetry","what_it_does":"Drives O run-init/systems/ask(handshake batch)/handshake/findings-parse/id-next/run-save/run-resume; telemetry is fire-and-forget inside O report","current_model":"inherit","current_effort":"none","reasoning_depth":"low","format_precision":"low","context_volume":"low","exploration_breadth":"low","blast_radius":"low","downstream_verification":"mechanical (_check_tools_report, run-resume fingerprint, STAGES)","self_correction_available":"none (resume replaces it)","spawns_per_run":"0 (inline)","recommended_model_step":"standard","recommended_effort":"low","rationale":"Transcription and sequencing inside a fixed method; every consequential check is enforced by the oracle in code. Lowest effort that exists; the session model is one step for the whole run so no economy option.","confidence":"high","evidence":["skills/spec-review/scripts/review_orchestrator.py:2350 — One probe renders a whole wave of asks, with no extra round trips per agent.","skills/spec-review/scripts/review_orchestrator.py:855 — a failed call, never a finding or a round: run the same stage again","skills/spec-review/scripts/review_orchestrator.py:1408 — fire-and-forget local telemetry"]},
  {"skill":"spec-review","unit":"orchestrator","lens_or_step":"triage per lens + crosslens","what_it_does":"On the quality brief with systems.triage ahead: keeps or drops raw findings per lens (bar: real, introduced, actionable) with a one-line reason, then one crosslens dedupe-only pass","current_model":"inherit","current_effort":"none","reasoning_depth":"medium-high","format_precision":"medium","context_volume":"medium","exploration_breadth":"low-medium","blast_radius":"medium","downstream_verification":"confirm-stage (keeps only; drops are final)","self_correction_available":"confirm-stage","spawns_per_run":"4 (3 per-lens + 1 crosslens)","recommended_model_step":"standard","recommended_effort":"high","rationale":"Precision side of the split: over-keeping is cheap (confirmer filters), over-dropping is silent — nothing re-reads dropped findings. High effort on per-lens triage; crosslens is dedupe-only and could be medium. Quality-first lean: step-up, thin evidence.","confidence":"medium-high","evidence":["skills/spec-review/scripts/review_orchestrator.py:1825 — You are stingy but never suppress a real defect to keep the count down.","skills/spec-review/scripts/review_orchestrator.py:2123 — Drop a finding ONLY if it duplicates another kept finding","skills/spec-review/contracts/run-sequence.md:105 — Triage editor, final assessor | spec-review-quality (read-only), with systems.triage ahead of the ask"]},
  {"skill":"spec-review","unit":"orchestrator","lens_or_step":"synthesis + merge recommendation","what_it_does":"Final/loop-final assessment on the quality brief: risk, testGaps, residualRisks, verdict; on fix runs the merge|fix-first|human claim that O report floors mechanically","current_model":"inherit","current_effort":"none","reasoning_depth":"high","format_precision":"medium","context_volume":"high","exploration_breadth":"medium","blast_radius":"high","downstream_verification":"both (derive_conclusion floor D-021; stop ask + user commit)","self_correction_available":"mechanical floor (cannot claim below state)","spawns_per_run":"1 (+1 per fix run)","recommended_model_step":"standard","recommended_effort":"high","rationale":"The run's one outward-facing judgement; the floor stops descending but not an unjustified merge when the state computes merge. Standard step because every merge input came from independent stages; high effort for the synthesis. Quality-first step-up is defensible but evidence is thin.","confidence":"medium-high","evidence":["skills/spec-review/scripts/review_orchestrator.py:2175 — recommendation: merge | fix-first | human — merge only if every finding is fixed, the checks are green","skills/spec-review/scripts/review_orchestrator.py:1317 — a claim may escalate to fix-first or human, never below the state the report itself shows","skills/spec-review/gates/recommendation.md:67 — The assessor's recommendation is a claim the oracle checks, not a judgment it trusts"]},
  {"skill":"spec-review","unit":"orchestrator","lens_or_step":"fix-round dispatch + re-verification","what_it_does":"Per round: fix-snapshot, fixer spawn, fix-check guard, gate re-run, one verify per tracked finding, fix-review; skipped/outOfScope burn no round","current_model":"inherit","current_effort":"none","reasoning_depth":"low-medium","format_precision":"low","context_volume":"medium","exploration_breadth":"low","blast_radius":"medium","downstream_verification":"mechanical (fix-check, O gate, derive_conclusion, unknown-status error)","self_correction_available":"fix-rounds","spawns_per_run":"0 (inline)","recommended_model_step":"standard","recommended_effort":"medium","rationale":"Loop safety is code; the session books N verifier replies and folds gate tails into round>=2 asks. Medium not low because a dropped finding here changes the floor. Cost-first: low.","confidence":"high","evidence":["skills/spec-review/contracts/run-sequence.md:21 — O fix-check --head H --stash-count N --tree T after it | error fixer-moved-head / fixer-touched-stash → abort the loop","skills/spec-review/scripts/review_orchestrator.py:1307 — unknown fix status — one of:"]},
  {"skill":"spec-review","unit":"scout","lens_or_step":"preflight map","what_it_does":"Read-only bounded map (modules<=8, conventions<=6, riskAreas<=6) that rides reviewer and final asks as context; never findings; confirmers/triage/fixer never see it","current_model":"inherit","current_effort":"none","reasoning_depth":"medium","format_precision":"medium","context_volume":"medium","exploration_breadth":"high","blast_radius":"low-medium","downstream_verification":"none in code; consumers told to verify; failure degrades to raw target","self_correction_available":"none (degrades under notCovered)","spawns_per_run":"1 (0 on fix_from)","recommended_model_step":"economy","recommended_effort":"medium","rationale":"Clearest recall-biased, filtered unit: nothing it says is evidence, failure degrades. A cheap model's plausible failure (generic convention) costs orientation, not a verdict. Thin evidence: no eval isolates the scout; quality-first keeps standard.","confidence":"medium","evidence":["skills/spec-review/agents/spec-review-scout.md:8 — Read-only and bounded; reports a map, never findings.","skills/spec-review/contracts/panel.md:131 — A failed scout degrades to the raw target with a `notCovered` line; it never stops the run.","skills/spec-review/scripts/review_orchestrator.py:1843 — a map entry is context to verify, not evidence to cite."]},
  {"skill":"spec-review","unit":"correctness","lens_or_step":"lens","what_it_does":"Reads the full diff file + untracked files, opens call sites; reports logic, edge-case, error-handling, concurrency and contract defects a reasonable author would fix","current_model":"inherit","current_effort":"none","reasoning_depth":"high","format_precision":"high","context_volume":"high","exploration_breadth":"medium","blast_radius":"high","downstream_verification":"confirm-stage (keeps); a miss is silent","self_correction_available":"confirm-stage","spawns_per_run":"1 (x parts in project mode)","recommended_model_step":"standard","recommended_effort":"high","rationale":"Silent-miss case: over-report is filtered twice, a missed race is final. inherit IS the full model D-012 gave the reviewer; the 2026-10-05-e2 eval passes on it (small target). Quality-first: step-up, stated lean.","confidence":"medium-high","evidence":["skills/spec-review/agents/spec-review-correctness.md:41 — do not stop at the first issue. Open the surrounding files for context","skills/spec-review/scripts/review_orchestrator.py:783 — \"severity\": it.get(\"severity\") if it.get(\"severity\") in SEV_RANK else \"medium\"","skills/spec-review/decisions/007-precision-over-recall.md:17 — a findings cap hides the sixth real defect"]},
  {"skill":"spec-review","unit":"security","lens_or_step":"lens","what_it_does":"Identifies entry points the target touches, follows each untrusted value to every sink, reports only demonstrable vulnerabilities with a reachable path","current_model":"inherit","current_effort":"none","reasoning_depth":"high","format_precision":"high","context_volume":"high","exploration_breadth":"high","blast_radius":"high","downstream_verification":"confirm-stage (keeps); a miss is silent","self_correction_available":"confirm-stage","spawns_per_run":"1 (x parts in project mode)","recommended_model_step":"step-up","recommended_effort":"high","rationale":"Widest exploration (sinks outside the diff), highest cost of a silent miss, and the path-or-silence rule already suppresses cheap noise. Step-up is a quality-first lean on thin evidence (seeded eval's two security rows found on inherit); cost-first: standard/high.","confidence":"medium","evidence":["skills/spec-review/agents/spec-review-security.md:44 — follow each untrusted value to every sink it can reach","skills/spec-review/agents/spec-review-security.md:47 — A vulnerability you cannot show a reachable path for is speculation — do not report it.","skills/spec-review/protocol/panel-protocol.md:31 — high = data loss, crash, wrong result, or security compromise."]},
  {"skill":"spec-review","unit":"quality","lens_or_step":"lens","what_it_does":"Judges complexity, over-engineering, naming, doc drift, design fit vs surrounding code + labelled Fowler baseline, test coverage and tests that cannot fail","current_model":"inherit","current_effort":"none","reasoning_depth":"medium-high","format_precision":"high","context_volume":"high","exploration_breadth":"medium-high","blast_radius":"medium","downstream_verification":"triage + confirm-stage","self_correction_available":"confirm-stage","spawns_per_run":"1 (x parts in project mode)","recommended_model_step":"standard","recommended_effort":"medium","rationale":"Most method-bound lens (enumerated rubric, repo overrides, 'possible <smell>' label) and lowest-cost misses; its precision risk is what triage/confirm absorb, so recall is bought with effort, not a step. Recorded eval shows brief text, not tier, moved the failing criterion. Quality-first: effort high.","confidence":"medium-high","evidence":["skills/spec-review/agents/spec-review-quality.md:112 — Always a judgement call: report a smell as \"possible <smell name>\", never a hard violation","skills/spec-review/agents/spec-review-quality.md:48 — read the test files before claiming a gap, and read the assertions before trusting a test.","skills/spec-review/evals/results/2026-10-05-e2.md:11 — the exact criterion that failed 2026-10-04 (then low vs medium floor) now passes under the calibrated quality brief"]},
  {"skill":"spec-review","unit":"confirmer","lens_or_step":"independent confirmation of one kept finding","what_it_does":"Re-derives ONE finding from the code alone (lines exist, claim holds, change introduced it) using a hunk file; answers verified or unconfirmed; never drops","current_model":"inherit","current_effort":"none","reasoning_depth":"medium-high","format_precision":"high","context_volume":"low-medium","exploration_breadth":"low","blast_radius":"high","downstream_verification":"fix-rounds (fixer skip is ruled on) + human-gate on unconfirmed","self_correction_available":"fix-rounds","spawns_per_run":"N (one per kept finding; 0 in fast mode)","recommended_model_step":"standard","recommended_effort":"medium","rationale":"Asymmetric: under-confirming is safe (labelled, floors to human); a suggestible confirmer that rubber-stamps sends the fixer into code — the one path heuristic 3 does not make cheap. Must be the lens's peer in reasoning, so not economy; narrow scope argues against high by default. Quality-first: effort high.","confidence":"medium-high","evidence":["skills/spec-review/agents/spec-review-confirmer.md:29 — A reviewer kept one finding; you re-derive it from the code alone","skills/spec-review/agents/spec-review-confirmer.md:9 — a finding is never dropped for failing.","skills/spec-review/scripts/review_orchestrator.py:2141 — the finding predates the change — answer unconfirmed."]},
  {"skill":"spec-review","unit":"verifier","lens_or_step":"rules on one fix per round","what_it_does":"In the current tree, no before-diff: fixed|unfixed|worse on an attempted fix, rejected-valid|rejected-invalid on a skip; checks test hunks for weakened tests","current_model":"inherit","current_effort":"none","reasoning_depth":"medium-high","format_precision":"high","context_volume":"low-medium","exploration_breadth":"low","blast_radius":"high","downstream_verification":"mechanical (O gate, fix-review, derive_conclusion) + human commit","self_correction_available":"fix-rounds (bounded 2)","spawns_per_run":"~N per round (0 on review-only)","recommended_model_step":"standard","recommended_effort":"high","rationale":"A false `fixed` is terminal — it is what makes merge reachable; the gate cannot see semantic fixes and fix-review looks only for NEW defects. 'Minimal and sound without seeing the before' is the hardest narrow read in the skill. Cost-first: effort medium.","confidence":"medium-high","evidence":["skills/spec-review/agents/spec-review-verifier.md:67 — the code before the fix is not yours to diff — so judge `minimal` from the location itself","skills/spec-review/agents/spec-review-verifier.md:60 — A fix that deletes, loosens or skips a test to make a finding go away is not a fix: `worse`","skills/spec-review/scripts/review_orchestrator.py:2231 — Answer fixed only if the defect itself is resolved — cosmetic proximity is not a fix."]},
  {"skill":"spec-review","unit":"fixer","lens_or_step":"writes the fix (only writer)","what_it_does":"Fixes confirmed findings in the working tree: minimal, repo style, never commits, never weakens a test, one targeted test file; reports addressed/skipped/outOfScope/changedPaths/notes","current_model":"inherit","current_effort":"none","reasoning_depth":"high","format_precision":"medium","context_volume":"high","exploration_breadth":"medium","blast_radius":"high","downstream_verification":"both (fix-check guard, O gate, test_hunks → verifier, fresh-eyes fix-review; human commit)","self_correction_available":"fix-rounds (bounded, default 2)","spawns_per_run":"1 per round (<=2 by default)","recommended_model_step":"standard","recommended_effort":"high","rationale":"Rule 4 does not fire (uncommitted, commit is the user's), so standard. Effort high: an author turn finding the sound minimal fix and pinning behaviour without weakening a test — the class D-012 kept on the full model. Not economy at any posture: a weak fixer burns one of two rounds.","confidence":"high","evidence":["skills/spec-review/agents/spec-review-fixer.md:36 — Never commit. Not once, not at the end, not \"to tidy up\".","skills/spec-review/agents/spec-review-fixer.md:140 — Fix exactly what the finding demonstrates — the minimal change that resolves the defect itself.","skills/spec-review/agents/spec-review-fixer.md:163 — Fix rounds: bounded, default 2"]}
]
```

## 5. Pinning surface

What changes if a `model:` or `effort:` line on a spec-review brief changes:

- **`skills/spec-review/tests/test_review_orchestrator.py:1025-1041`** (`test_reader_briefs_grant_files_only`) asserts every reader brief's frontmatter matches `^model: inherit$` and `^tools: Read, Grep, Glob$`, and the fixer's `^tools: Read, Grep, Glob, Bash, Write, Edit$`; line 1038-1040 pins the closed brief list. A `sonnet` scout fails line 1033; this is the first test to re-pin.
- **`tools/tests/test_agent_defs.py:200`** asserts the generated droid def carries `model: inherit`; **`tools/agent-defs.py:26,169`** writes `model: inherit` ALWAYS for droid defs ("model steps belong on the Task call (complexity), not the def") and parses `effort` at :139 but emits none. A step-up for security is therefore invisible on Droid until the session's Task call carries `complexity: heavy` — the brief line alone does nothing there.
- **`tools/tests/test_omp_defs.py:122-125`** asserts no archetype carries `effort:` → no `thinking-level:` line; **`tools/omp-defs.py:27-37,136`** maps `model: sonnet` → `@smol` and acts only on `effort: low`. Adding `effort: low` to any spec-review brief changes the omp output; `effort: medium|high` is silently dropped on omp (and everywhere else) today.
- **`tools/tests/test_grade.py:56-57`** treats `sonnet` as the one exempt tier name (rubric G6); a `sonnet` scout passes the grader, any other name would not.
- **`tools/tests/test_parity.py`** — the quality and fixer briefs are shared archetypes (quality = spec-review only; fixer carries the kit-wide rules); the generated `§ Engineering rules` / `§ Budgets` sections (`tools/kit-rules.py`, from `rules/engineering-rules.md` and `rules/agent-limits.md`) are regenerate-only and must stay byte-identical.
- **Generated views**: root `agents/spec-review-*.md` (`tools/agent-defs.py`), `plugin.json` / `marketplace.json` (`tools/plugin-manifest.py` — carries no model/effort fields today, :49), and `python3 tools/drift-check.py` (manifests, parity, descriptions). Run drift-check after any brief edit; never hand-edit the root copies.
- **ADRs that would need a companion entry** (append-only, C-05): spec-review D-027 (briefs for the judge roles; "Read-only is mechanical"), D-028/D-031 (shell-less readers + tools report — unaffected by model but the handshake reads the brief frontmatter at call time, `_brief_tools` :824, so a frontmatter edit is live on the next spawn), D-002/D-007/D-008 (precision-over-recall and the scout's no-findings rule — the basis for the recall/precision split above), kit D-012 (reviewer on the full model), kit D-052 (strength is a model step), kit D-067 (recorded eval results go stale when the surface they ran on changes — the six `evals/results/*.md` were re-recorded on `inherit` and would need re-recording for a changed scout or security).
- **Harness notes**: HARNESS-FACTS records that every spec-review reader is generated shell-less and that the oracle hands a reader its diff as a file; nothing records a run of `<model>+1` through a Task call, nor what `@smol` returns for a scout-shaped ask. Both are assumptions this report leans on and should become facts (one recorded run each) before the scout economy step and the security step-up are trusted.
