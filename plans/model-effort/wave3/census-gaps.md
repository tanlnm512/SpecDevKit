# Census gaps — the seven unscored spawn units

Wave 2d. Read-only pass over `/Users/lnmtan/Projects/others/SpecDevKit` (paths below are relative to that root; nothing in the repo or `$HOME` was edited, no git writes). The one write is this file. Sources: the kit's own contracts, briefs, ADRs and oracle (grepped, then the hits' neighbourhoods read), the seven Wave 1 reports and the Wave 2 census / calibration / matrix, plus four read-only invocations of `skills/spec-review/scripts/review_orchestrator.py` (`findings-parse --text`, `scope`, `systems`) whose results are marked **probe** below.

**Conventions.** Step = `economy` | `standard` | `step-up`; effort = reasoning effort `low` | `medium` | `high`. The JSON block's `recommended_*` cells are the **quality-first** values (the matrix's rule R-1: "quality-first is the recommendation"); the balanced and cost-first cells are stated in each section wherever they differ. On Droid every def is forced to `model: inherit` (HARNESS-FACTS.md:36), so a step rides the Task call's `complexity` — under the memo's § 3 mapping (b): `step-up` → `heavy`, `standard` → `medium`, `economy` → `light`; and an effort other than omp's `low` reaches a spawn only through that tier table. Those two facts are the memo's, not re-derived here.

**One cite corrected.** The Wave 1 spec-review report cites `run-sequence.md:105` for the assessor's carrier. The line is `skills/spec-review/contracts/run-sequence.md:119` today (the file's `fix-review` ctx line at :82 and its neighbours sit above it; the census already cites :119-122 for the same table). Every line number below was re-read on the current tree, and every quote in the JSON block was checked mechanically against the cited lines. Two kinds of quote are not literal file substrings and say so or are joined with ` / `: a quote from one of the oracle's ask builders is the **rendered ask text** — the string literals concatenated as the spawn receives them — and the two `REQUIRED_TOOLS` entries are marked paraphrase.

**What was not established, up front.** (a) Whether a per-lens triage runs in fast mode — the Mode paragraph says no, the oracle's resume skeleton reserves slots for it. (b) Who triages or confirms a `fix-review` finding before the next fixer round — no contract line says. (c) Whether spec-build's light form replaces the full `/spec-review branch` run or the auditor's spawn — one sentence, two readings. (d) Which diff file the light-form lenses read — unnamed in the contract. Each is marked again under its unit.

---

### spec-review · correctness* — fast-mode `general` review (one combined lens; inline confirmation)

\* `correctness` is the census's unit. The spawn rides **whichever of the three lens briefs the session picks** (D-031:42-43), so `correctness` is a label, not the carrier.

**What it is and who runs it.** When the scope fits the fast bounds, `mode auto` — the default — runs one reviewer carrying the `general` lens in place of the three lens spawns, and confirmation runs inline. It is a lens-reviewer spawn on ONE of `spec-review-correctness` / `-security` / `-quality`, with `systems.general` (a system string `O systems` returns) ahead of the same `review` ask every lens gets, over that brief's own body. It has no brief of its own. The census marks it optional because its default path fixes `full`; under the kit's own default it is the path every diff of ≤ 400 added lines in ≤ 5 files takes.

- skills/spec-review/SKILL.md:285-287 — "**Mode** — `auto` (default) is `fast` when scope's `fast_mode_default` holds (≤ 400 added lines, ≤ 5 files), else `full`: three lenses, each kept finding confirmed independently. `fast` findings are self-checked."
- skills/spec-review/contracts/run-sequence.md:117 — "| Lens reviewer | `spec-review-correctness` / `spec-review-security` / `spec-review-quality` (fast mode: one of them with the `general` lens) | the one spawned: `correctness`, `security` or `quality` |"
- skills/spec-review/decisions/031-oracle-checks-the-tools-report-in-code.md:41-43 — "the fast-mode general reviewer and the fresh-eyes fix reviewer on the lens type the session picked."
- skills/spec-review/scripts/review_orchestrator.py:70-71 — `FAST_MAX_LINES = 400` / `FAST_MAX_FILES = 5`
- skills/spec-review/scripts/review_orchestrator.py:1816-1818 — "You are the sole reviewer on a small change. You combine three lenses — correctness (logic, edge cases, error handling), security (untrusted input, secrets, permissions), and quality (complexity, tests that fail to cover changed behavior, design fit with the patterns the surrounding code establishes)"

**Inputs.** The `review` ctx: base, run_dir, files_n, lines, over_cap, untracked, lens (= `systems.general`), gate_line, intent, scout_map — the oracle-written `diff.patch` under `<run_dir>/reader-files/`, the untracked files listed in the ask, the scout map (the scout runs in fast mode too), the repo's AGENTS.md/CLAUDE.md, the gate sentence. One context opens what all three lenses need: call sites, sinks outside the diff, the test files.

- skills/spec-review/contracts/run-sequence.md:63-65 — "`review`: base, run_dir, files_n, lines, over_cap, untracked, lens (a `systems.lenses` entry, or `systems.general` in fast mode), gate_line, intent, scout_map"
- skills/spec-review/contracts/panel.md:138 — "The step runs in fast mode too: one bounded turn buys every reviewer the same starting ground."
- skills/spec-review/scripts/review_orchestrator.py:2063 — "3. Report only findings from your lens: {ld['focus']}"

**Output contract.** The lens findings grammar (`where`, `what`, `evidence`, `severity`, `impact`), reply opening `tools: …`; handed to `O findings-parse --role <the lens type spawned>` (the tools report is checked against that brief's `tools:` line, then the reply is parsed as JSON or markdown). Every finding is reported `unconfirmed (self-checked)`.

**What checks the output; what follows.**
- *Mechanical, shape only.* A malformed item (no `where` or `what`) is dropped silently; a bad severity falls back to `medium`; a missing lens reads `general`. **Probe:** `findings-parse --role correctness` on `tools: Read, Grep, Glob` + `[]` returns `{"status": "error", "error": "payload carried no actionable findings — every item was invalid or already marked fixed"}`, exit 1 — the same string an all-malformed reply gets, although the ask calls an empty list "the expected answer for a clean diff". No contract line tells the session to read that error as "clean"; `status: error` "stops the run". (The consequence — a clean fast review tripping on its own success path — is my inference; no test pins the reviewer-reply case.)
- skills/spec-review/scripts/review_orchestrator.py:771-772 — "if not isinstance(it, dict) or not it.get("where") or not it.get("what"): continue"
- skills/spec-review/scripts/review_orchestrator.py:900-902 — "if not tracked: return out(False, error="payload carried no actionable findings — every item was invalid or already marked fixed")"
- skills/spec-review/scripts/review_orchestrator.py:2070-2071 — "An empty findings list is the expected answer for a clean diff — never invent one to seem busy."
- *No confirmer.* "Confirmation run inline — no subagent dispatch, or `mode fast` — is not independent" (SKILL.md:185-189); run-sequence.md:126-129 lists per-lens triage, cross-lens and the confirmer under `full` only. The oracle's resume skeleton still reserves `triage-general` and `crosslens` slots in fast mode (review_orchestrator.py:1617-1624) — **not established** whether a triage spawn runs.
- *What follows.* The stage-3 final assessment, a fresh spawn on the quality brief, in every mode (SKILL.md:197-199) — it synthesises and does not re-read for detection. A verifier follows only when a fix loop runs, and only for findings this reviewer reported. Then the human: the report labels every finding, the commit is the user's.
- skills/spec-review/contracts/run-sequence.md:126-129 — "`full`: the three lens spawns, per-lens triage, cross-lens pass, one independent confirmer per kept finding. `fast`: one general reviewer and inline confirmation, so every finding is `unconfirmed (self-checked)`."
- skills/spec-review/SKILL.md:185-189 — "Confirmation run inline — no subagent dispatch, or `mode fast` — is not independent: mark each such finding `confirmation.self_checked: true` so the report labels it `unconfirmed (self-checked)`; a session never labels its own check `verified`."

**Current model / effort.** `model: inherit` via the carrier brief (spec-review-correctness.md:12, -security.md:14, -quality.md:14); no `effort:` line on any spec-review brief.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high (adversarial review + threat modelling + design-fit judgement in one context) | high (the lens grammar, parsed; a malformed item is dropped silently; an empty list returns `status: error`) | medium (bounded by the mode's cap, plus untracked files, call sites, sinks and test files for three lenses) | high (call sites, sinks outside the diff, test files — three lenses' territory) | high (sole reviewer: a miss is silent and an over-report reaches the fixer unconfirmed when `fix` is asked; the default path for every small diff) | mechanical (handshake + parse, shape only) + human-gate (self-checked labels, the user's commit); none for a miss | none (no confirm-stage, no triage; a fix round addresses only what was reported) | 1 (replaces 3 lenses + 3 triage + 1 crosslens + N confirmers) |

**Recommended step + effort.** Quality-first (JSON): **step-up / high**. Balanced: **step-up / high**. Cost-first: **standard / high** — never economy (format precision is high, rule 2; the miss is silent). On Droid: `complexity: heavy` at balanced and quality-first, `medium` only on the cost-first cell.

**Rationale.** Heuristic 1's step-up case in both clauses: blast is high and the miss is silent, and nothing mechanical covers the substance. The full-panel lens rows stayed at `standard` (balanced) on the strength of a confirm-stage that exists for over-reports and an eval run in `full` mode; the general reviewer has no confirm-stage at all, so heuristic 3's permission cannot be spent — and it is worse off than a lens in two more ways: one context carries three lenses with **one lens's rubric in its brief** (the other two arrive as a single `focus` sentence, review_orchestrator.py:1821-1822), and when `fix` is asked the fixer edits code on findings nobody independent confirmed (derive_conclusion lets `merge` be reached once they are `fixed`). It is also where most reviews happen: `auto` sends every small diff here. Evidence for recall on the session model is thin — the only recorded fast-mode run (E5) is inline, single-context, and its two findings are operator-output issues, which shows precision, not recall. The a-fortiori argument against R-11: if the full-panel correctness lens is standard / high balanced, a reviewer with strictly fewer second readers cannot be cheaper. **Dissent on record:** an owner who keeps R-11's standard may keep standard / high here too — but only with a recorded fast-mode run against the seeded fixture.

**How it differs from its nearest scored sibling** (matrix rows `correctness · lens`, `security · lens`, `quality · lens`): same ask renderer, same grammar, same parse, same scout map; what changes is every filter — no per-lens triage, no confirmer, no cross-lens pass — and the compression of three lenses into one context. Scores that move: exploration_breadth (high), downstream_verification (confirm-stage → none for keeps), self_correction (confirm-stage → none), spawns (3 → 1). Step: lens standard / high balanced → step-up / high; quality-first step-up / high on both.

**Confidence.** medium (mechanics are fixed in code and contract; recall evidence is one inline eval).

**Open questions.** (1) Which lens type should carry `general`? The contract leaves it to the session; only the quality brief carries the 12-smell baseline and the tests-that-cannot-fail rubric, only the security brief the six-side rubric — a general reviewer seated on `correctness` has neither in context. (2) Does a triage spawn run in fast mode (Mode paragraph: no; oracle skeleton: slots exist)? (3) An empty reply comes back as `status: error` (probe) — is that read as "clean" anywhere, and is it tested? (4) In fast mode with `fix_rounds > 0` the fixer is told it "receive[s] confirmed review findings" (review_orchestrator.py:1830) while fast-mode findings are `unconfirmed (self-checked)` — a contract tension no eval covers. (5) No recorded fast-mode run against `examples/review-target/`.

---

### spec-review · correctness* — fresh-eyes fix review (ask `fix-review`)

\* census unit; the carrier is "a read-only lens type" — the session picks one of the three lens briefs.

**What it is and who runs it.** After each fixer round and its verifiers, one fresh-eyes reviewer reads the cumulative change of exactly the paths the fixer touched and reports only NEW defects the fixes introduce. An inline role by decision (D-027 point 6): no brief of its own, `systems.fix_review` ahead of the ask, the lens brief's body behind it; its reply is handed over as `--role <the lens type spawned>`. A fresh spawn per ask, never the instance that wrote what it judges (run-sequence.md:110-112).

- skills/spec-review/contracts/run-sequence.md:122 — "| Fresh-eyes fix reviewer | a read-only lens type with `systems.fix_review` ahead of the ask | the lens type spawned: `correctness`, `security` or `quality` |"
- skills/spec-review/SKILL.md:223-224 — "A fresh-eyes reviewer scans the diff of exactly the paths the fixer touched, for NEW defects the fixes introduce."
- skills/spec-review/scripts/review_orchestrator.py:1836-1838 — "You are the fresh-eyes reviewer for an author's fixes. The author cannot see their own gaps; you can. You read only the cumulative diff of the paths the author changed, and you report NEW defects those fixes introduce — never the original findings, which separate verifiers own."
- skills/spec-review/decisions/027-briefs-for-the-independent-roles.md:72-73 — "each needs a brief of its own — a follow-up, not a gap papered over."

**Inputs.** `fix-review` ctx: paths, base, gate_green, repo_abs, test_hunks, run_dir — one oracle-written hunk file per path (the change to that path, fixes included), the current file contents where context matters, the repo block, and the test-hunks block (`O fix-check`'s mechanical scan: removed assertion lines, added skip markers). Never the scout map, the intent or the original findings.

- skills/spec-review/contracts/run-sequence.md:82 — "`fix-review`: paths, base, gate_green, repo_abs, test_hunks, run_dir"
- skills/spec-review/scripts/review_orchestrator.py:2264-2267 — "Read the cumulative change for exactly these paths from the hunk files above, one per path, and the current file contents where context matters; an empty hunk file means the diff shows nothing for that path — an untracked new file, read it in full. You hold no shell: a path whose hunk file is ABSENT above you did not see — do not work around it; report `not run: <why>` instead of findings."

**Output contract, and what it decides.** A findings list at the panel's bar — NEW defects only — or `not run: <why>`; a weakened test is reported as a high-severity finding. It decides whether the round leaves new defects behind: its findings enter `tracked` with lens `fix-review`, ids `fix-review-N`, and their own fix state, so the floor sees them (an unresolved one holds the report at `fix-first` or above); a clean fix-review is one of the three `merge` conditions. Checked by `O findings-parse --role <lens type>` (handshake + parse, shape only). The weakened-test side has two more readers — the mechanical `test_hunks` scan and the verifier, which receives the same block. For a missed NEW logic defect nothing re-reads: the verifier owns the original findings, the loop-final assessor synthesises, the user reads the report and commits.

- skills/spec-review/scripts/review_orchestrator.py:2268-2272 — "Judge the fix code as a fresh reviewer on a new change: report only NEW defects these fixes introduce — the same bar as the panel (real, introduced by these fixes, demonstrable from the code, the author would fix). Do not re-report the original findings; separate verifiers own those." + `_test_hunks_block(ctx, "report it as a high-severity finding naming the weakened test")`
- skills/spec-review/gates/recommendation.md:25-27 — "**merge** — every carried finding resolved (`fixed`, or `rejected-valid` — withdrawn on an upheld skip), every gate check green after the final round, and the fresh-eyes fix review surfaced nothing new."
- skills/spec-review/decisions/021-derived-recommendation-floor.md:37-39 — "Fresh-eyes findings and gate failures enter `tracked` with their own fix state, so the floor sees them; findings dropped at triage rightly do not count."
- skills/spec-review/contracts/panel.md:152-154 — "`id` — stable identity minted when the finding becomes tracked: `<lens>-<n>` at confirmation, `gate-N` / `fix-review-N` inside the loop"
- skills/spec-review/scripts/review_orchestrator.py:681-686, :704 — `test_weakening` lifts `removed_asserts` / `added_skips` per test path; `fix-check` returns `test_hunks=test_weakening(diff)`

**Current model / effort.** `model: inherit` via the carrier lens brief (correctness.md:12, security.md:14, quality.md:14); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high (adversarial review of fix code at the panel's bar; separating "introduced by these fixes" from pre-existing) | high (the lens grammar via findings-parse; `not run: <why>` on an absent hunk) | medium (hunks of the fixer-touched paths + current contents + test hunks) | medium (callers of what the fixes changed) | high (a NEW defect nobody reports reaches `merge` and the user's commit; an over-report costs a round) | mechanical (handshake + parse; `test_hunks` scan + verifier on the weakened-test side) + human-gate (loop-final assessment, stop ask, the user's commit); none for a missed NEW logic defect | fix-rounds (a reported new defect gets the next round; bounded, default 2); no independent confirmer for a fix-review finding | 1 per fix round (≤ 2 by default; 0 on a review-only run) |

**Recommended step + effort.** Quality-first (JSON): **step-up / high**. Balanced: **standard / high**. Cost-first: **standard / high** (never economy: format precision high). On Droid: `complexity: heavy` quality-first, `medium` otherwise.

**Rationale.** The correctness lens's silent-miss shape (R-11: step-up quality-first, standard balanced) with two things that keep the balanced cell at standard — the scope is only the fixer's paths, and the weakened-test side has a mechanical scan plus the verifier — and one that makes the quality-first lean firmer: a new logic defect introduced by a fix has no second reader at all, and C-5's four conditions hold for it. Effort high is rule 5 (adversarial review). **Under C-2 this ask is the hard case:** "the lens type the session picked" means its step cannot be pinned to one brief's `model:` line — whichever lens brief carries it must be the step-up one, or the step rides the call (on Droid, the Task call's `complexity`). D-027 already names the clean fix: a brief of its own.

**How it differs from its nearest scored sibling** (matrix row `correctness · lens`): narrower scope (fix-touched paths only); no scout map or intent; reads the cumulative diff rather than the change; its findings are not independently confirmed before the next round (**not established** — no brief mentions `fix-review`; eval e4 records one finding "correctly triaged out as pre-existing" without naming who triaged; my reading is the orchestrator session, inline). Same grammar, same parse. Cells: lens standard / high balanced, step-up / high quality-first → identical.

**Confidence.** medium.

**Open questions.** (1) Who triages, and who confirms, a fix-review finding before the next round's fixer acts on it? (2) Which lens type is the natural carrier — pin it (correctness reads as the default), or ship the brief D-027 names as a follow-up. (3) No eval seeds a fix that introduces a new defect; e4 is the only recorded run that mentions a fix-review finding at all.

---

### spec-review · quality — fix-loop final assessment (ask `loop-final` → `report --kind fix`)

**What it is and who runs it.** The assessment that closes the fix loop: one fresh spawn on the `spec-review-quality` brief (read-only), "the triage editor, for a consistent scale". Carrier, verified: the role table's row names the "final assessor" on `quality` — at **run-sequence.md:119**, not :105 — and two ADRs name the fix-loop assessor on `quality` explicitly; the role table itself has no row of its own for it.

- skills/spec-review/contracts/run-sequence.md:119 — "| Triage editor, final assessor | `spec-review-quality` (read-only), with `systems.triage` ahead of the ask | `quality` |"
- skills/spec-review/decisions/028-readers-run-no-shell.md:12-13 — "`spec-review-quality` runs the triage editor, the final assessor and the fix-loop assessment"
- skills/spec-review/decisions/031-oracle-checks-the-tools-report-in-code.md:40-41 — "a stage seated on a brief names that brief: the triage editor, the cross-lens pass and the two assessors run on `quality`"
- skills/spec-review/contracts/run-sequence.md:155-158 — "Fix loop, per round n: `run-save --stage fix-<n>-snapshot` → fixer → `fix-<n>-check` → `fix-<n>-gate` → verify each finding (`fix-<n>-verify`) → fix-review (`fix-<n>-review`) → next round; then `loop-final` → `report --kind fix`."

**Inputs.** `loop-final` ctx: tracked (every tracked finding with its fix state and fixNote), rounds_used, gate_green, changed_paths, project, base, scout_map, run_dir — the oracle-written `diff-with-fixes.patch` ("the change as it now stands, fixes included") where it needs to judge, and the test files.

- skills/spec-review/contracts/run-sequence.md:83-84 — "`loop-final`: tracked, rounds_used, gate_green, changed_paths, project, base, scout_map (a diff-shaped target also `run_dir`)"
- skills/spec-review/scripts/review_orchestrator.py:2294-2295 — "read the diff file `{diff[0]}` (the change as it now stands, fixes included) where you need to judge it, and read the test files before claiming a test gap."

**Output contract, and what it decides.** risk, testGaps, residualRisks, a two-to-three-sentence verdict, and the `merge | fix-first | human` claim. The oracle decides the claim's floor from state: below it is an error, absent is filled, escalated stands; `report --kind fix` also derives the stop ask from state, never from the claim. So the assessor's own judgement is (a) the escalation the state cannot compute — a contested skip, contestable fresh-eyes findings — and (b) risk / test gaps / residual risks, which are human-facing; residual risks become the `backlog_offer` the user may park.

- skills/spec-review/scripts/review_orchestrator.py:2301-2304 — "recommendation: merge | fix-first | human — merge only if every finding is fixed, the checks are green, and nothing new surfaced; human when judgment calls or unconfirmed residue remain. The oracle derives the floor from the tracked findings and rejects a claim below it (escalating is always allowed), so claim what the state shows."
- skills/spec-review/scripts/review_orchestrator.py:959-964 — `derive_conclusion` docstring: "`human` while an out-of-scope widening call, unconfirmed findings, or a standing infrastructure-or-unknown CI row … remains, `fix-first` while ordinary findings or gate failures persist, else `merge`."
- skills/spec-review/scripts/review_orchestrator.py:1314-1323 — "a claim may escalate to fix-first or human, never below the state the report itself shows"
- skills/spec-review/decisions/021-derived-recommendation-floor.md:22-26 — "A claim at or above the floor stands — `human` and `fix-first` on judgment the state cannot compute (a contested skip, contestable fresh-eyes findings) remain the assessor's to make, and escalation is always allowed."
- skills/spec-review/gates/recommendation.md:46-47 — "The assessor's recommendation is a claim the oracle checks, not a judgment it trusts"
- skills/spec-review/scripts/review_orchestrator.py:1417-1418 — "Residual-risk lines for the user to park in specs/BACKLOG.md — offered only where that file exists."

**Current model / effort.** `model: inherit` (spec-review-quality.md:14); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high (cross-document synthesis: every fix verdict + the gate + the diff with fixes + tests + the scout map; the escalation judgement) | medium (free-text fields + one enum claim, floored in code; an absent claim is filled) | high (the change as it now stands + test files + the tracked list) | medium (the diff with fixes where it judges; test files) | high (the claim is the run's one outward-facing judgement; residual risks can be parked on the user's yes) | both (mechanical floor + stop ask derived from state; the report and the user's commit) | mechanical floor (cannot claim below the state; may escalate) — the loop is over; another round is an option only when `changed_since` is named | 1 per fix run (0 on a review-only run) |

**Recommended step + effort.** Quality-first (JSON): **step-up / high**. Balanced: **standard / high**. Cost-first: **standard / medium** (the sibling row's merged cell; C-9 would keep the effort at high). On Droid: `complexity: heavy` quality-first, `medium` balanced.

**Rationale.** Identical to the matrix row `quality · final assessment` — same brief, same kind of synthesis — and this ask is the one that always carries the claim (a review-only final never issues a recommendation). C-5's four conditions do not all hold: the one output with consequence has a mechanical floor and the user reads the rest before committing, so the step-up is a quality-first lean on thin evidence, not an earned step. If anything the lean is thinner here than on the stage-3 final: more of this assessor's `merge` inputs were produced by independent stages (a verifier verdict per finding, the fix-review, the gate re-run).

**How it differs from its nearest scored sibling** (matrix row `quality · final assessment`, which the Wave 1 analyst's text already covered as "final / loop-final"): the review-only final issues no recommendation; the loop-final always does and the oracle floors it. It reads `diff-with-fixes.patch`, not the original diff. Its inputs are per-finding fix verdicts rather than a summary of confirmed / unconfirmed findings. Same cells at every posture; nothing to add beyond the label.

**Confidence.** medium.

**Open questions.** (1) The role table should carry a row for the fix-loop assessor (today only D-028 and D-031 name it). (2) The role table puts `systems.triage` ahead of the assessor's ask, yet the loop-final ctx carries the scout map, which triage never sees — consistent with SKILL.md:197, worth one contract line. (3) Is the assessor's `risk` read by anything downstream beyond the stop ask and the backlog offer? (carried from the Wave 1 row.)

---

### spec-build · correctness — light-form review
### spec-build · security — light-form review
### spec-build · quality — light-form review

The three share one contract sentence, so the mechanics are stated once and the per-lens scores follow.

**What it is and who runs it.** When "the full oracle run is out of proportion to the change", the delivery pass's light form is the three spec-review review briefs spawned directly on the diff. Spawned by the spec-build orchestrator (delivery pass step 3). The briefs are spec-review's — `spec-review-correctness` / `-security` / `-quality` — and are **not shipped in spec-build's package** (`skills/spec-build/agents/` holds `auditor.md` and `developer.md` only). The sentence entered in commit `f34feaf`; no D-###, test, eval or other mention in spec-build names it (grep over the package, CHANGELOG included).

- skills/spec-build/contracts/delivery-pass.md:74-79 — "When the full oracle run is out of proportion to the change, the light form is the three review briefs (correctness, security, quality) spawned directly on the diff, each finding verified by reading its cited lines before it is reported — say in the summary that this form ran and what it did not cover (no independent confirmation stage)."
- AGENTS.md:62-64 — "**Skills are self-contained by packaging** — each `skills/<name>/` ships alone (marketplace `source: ./skills/<name>`), so content used by several skills is duplicated on purpose and pinned by tests."

**Inputs.** "the diff" — the contract does not name the file. The only diff the pass has on disk is the auditor's `reviewer-diff.patch`, "the complete final diff written beside your payload" — my reading, labelled. The briefs are the shell-less readers ("you hold no shell, so it hands you the diff as a file") that expect "the diff file the ask names"; spec-build ships no `review_orchestrator.py`, so there is no `O systems` lens text, no run folder and no `over_cap` paging sentence — the brief body plus whatever ask the session writes is the whole context. No scout map (spec-build has no scout).

- skills/spec-build/agents/auditor.md:49-52 — "the base SHA and the path of `reviewer-diff.patch`, the complete final diff written beside your payload — you hold no shell and run no git."
- skills/spec-review/agents/spec-review-correctness.md:39-41 — "In a diff review, read the FULL diff from the diff file the ask names, plus every untracked file the ask lists, in full (the diff file never shows them)"
- skills/spec-review/agents/spec-review-correctness.md:12-13 — "model: inherit" / "tools: Read, Grep, Glob"

**Output contract, and what checks it.** The brief's findings list (`where`, `what`, `evidence`, `severity`). Nothing mechanical: spec-build ships no oracle (so no `findings-parse`, no handshake for a lens reply), and its `digests.py` — byte-identical to spec-design's — has no row for a lens role. "each finding verified by reading its cited lines before it is reported" — the subject is unstated; the same sentence's "(no independent confirmation stage)" rules out a confirmer, so I read it as the orchestrator session's inline self-check, which spec-review's own rule calls "not independent". The session must say in the summary that this form ran and what it did not cover. Then "Resolve every BLOCK; own or rule every WARN/NIT" — the auditor's grammar; the lens grammar has severities, not BLOCK/WARN/NIT, and the mapping is unstated. Then the delivery summary and the user's explicit yes (dod gate 10 SIGN-OFF, MANUAL; gate 8 REVIEW, MANUAL). A finding that fails something opens a fix round and the ENTIRE pass re-runs.

- skills/spec-discover/scripts/digests.py = skills/spec-build/scripts/digests.py = skills/spec-design/scripts/digests.py (byte-identical, `cmp`); skills/spec-build/scripts/digests.py:178-187 — `REQUIRED_TOOLS = {` … `}` — paraphrase of the table: developer, analyst, architect, tester, auditor, panelist, integrator, release-manager — no lens role
- skills/spec-review/SKILL.md:185-186 — "Confirmation run inline — no subagent dispatch, or `mode fast` — is not independent"
- skills/spec-build/contracts/delivery-pass.md:80 — "Resolve every BLOCK; own or rule every WARN/NIT."
- skills/spec-build/contracts/delivery-pass.md:85-89 — "**Delivery summary → the user's yes** — … the review findings with each resolution or ruling … Tick and commit only on the user's explicit yes to this summary"
- skills/spec-build/scripts/audit.py:2270-2271 — `(8, "REVIEW", "MANUAL", "auditor BLOCKs = 0; WARN/NIT fixed or parked to specs/BACKLOG.md")`
- skills/spec-build/scripts/audit.py:2274 — `(10, "SIGN-OFF", "MANUAL", "explicit yes on the summary")`
- skills/spec-build/contracts/delivery-pass.md:216-218 — "Anything fails → nothing ticked, nothing committed: localize with the scope diff, run the fix round, and re-run the ENTIRE pass from its proof step"

**What "light" changes, against the full spec-review panel.** Removed: the scout; the per-lens triage; the cross-lens pass; the independent confirmer; the final-assessment spawn (the orchestrator's summary is the synthesis); the handshake and the parse; a fix loop of its own (spec-build's fix round instead). **Not** changed: the scope — the diff is the whole spec's implementation diff, not a smaller one — and the brief, which keeps its full rubric. Two other readers sit in the same pass: the auditor in implementation-diff mode (always on the default path; its checks include "Unsafe change — injection, unsafe deserialization, missing authorization/authentication check, secret exposure", auditor.md:100-103) and `audit.py mutate` ("a survived mutant is a test gap", delivery-pass.md:67-68) — if the light form is additive (open question 1).

**Current model / effort.** `model: inherit` on each lens brief (correctness.md:12, security.md:14, quality.md:14); no `effort:` line.

**Rubric scores.**

| lens | reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|---|
| correctness | high | high | high (the whole implementation diff; no `over_cap` paging because no oracle renders the ask) | medium | high (a miss is silent and lands in C1 after the user's yes) | human-gate (the summary → explicit yes; dod 8 and 10 MANUAL) + a non-independent inline self-check; no mechanical check of the lens's own output | confirm-stage (inline self-check, not independent) + fix-rounds (the pass re-runs whole) | 1 (3 for the form; 0 on the default path) |
| security | high | high | high | high (sinks outside the diff) | high | same | same | 1 (3 for the form; 0 on the default path) |
| quality | medium-high | high | high (diff + changed files + test files) | medium-high | medium (an over-flagged smell now reaches the summary unfiltered; a missed test gap keeps a mechanical second reader in `audit.py mutate`) | human-gate + inline self-check; mechanical only for test gaps (`mutate`) | confirm-stage (inline) + fix-rounds | 1 (3 for the form; 0 on the default path) |

**Recommended step + effort.**

| lens | quality-first (JSON) | balanced | cost-first | on Droid |
|---|---|---|---|---|
| correctness | **step-up / high** | standard / high | standard / high | `heavy` quality-first; `medium` otherwise |
| security | **step-up / high** | step-up / high | standard / high | `heavy`; `medium` on the cost-first cell |
| quality | **standard / high** | standard / medium | standard / medium (nothing cheaper offered: format precision high) | `medium` |

**Rationale.** The lens and its silent miss are the same as in the full panel; what the light form removes is every second reader the full panel's score leaned on (triage, confirmer, final assessor, the oracle's parse). So no lens may be cheaper here than there at the same posture. Correctness: C-5's four conditions now hold outright (no mechanical coverage; the inline self-check can see a false positive, never an omission), so the quality-first step-up stands on firmer ground than R-11's; the balanced cell stays standard / high because three separate lenses still read with their full rubrics, the auditor reads the same diff in the same pass, and the pass's proofs, regression gate and `mutate` cover the test-passing substance. Security: identical cells to the full panel; the routing of auth / persistence / migration changes to the full oracle (delivery-pass.md:72-74) narrows what reaches the light form without changing the per-spawn need. Quality: identical cells; losing triage and confirmation raises the cost of over-reporting, which is an argument for effort, not a step, and test gaps keep a mechanical second reader. Effort high on correctness and security is rule 5 (adversarial review, threat modelling). Under C-2 the brief's step is the maximum over its modes, so pinning correctness at step-up for the light form also raises spec-review's correctness lens and its fast-mode carrier — which the quality-first column already does.

- skills/spec-build/contracts/delivery-pass.md:71-74 — "The auditor is one reader: for a change touching auth, persistence, or a migration — or whenever the user asks — also run `/spec-review branch` and treat its confirmed findings like the auditor's."

**How it differs from the full spec-review lens score.** Full panel (matrix): correctness standard / high balanced, step-up / high quality-first, with a confirm-stage for over-reports and a mechanical parse; security step-up / high, cost-first standard / high; quality standard / medium balanced, standard / high quality-first, with triage + confirm absorbing over-reports. Light form: same reasoning, format, context and blast per lens; downstream_verification loses the confirm-stage and the parse (human-gate + inline self-check instead); self_correction loses the confirm-stage. Cells: correctness and security unchanged at quality-first and never cheaper at any posture; quality unchanged. The recommendation is therefore "not cheaper than the full panel, and the quality-first lean is better earned here" — not a new number.

**Confidence.** low — one sentence of contract, no ADR, no test, no eval, an ambiguous trigger, and the briefs are not in the package.

**Open questions (shared).** (1) Additive or substitutive — does the light form replace the `/spec-review branch` oracle run (the words "full oracle run") or the auditor's spawn? Under the first reading the auditor is a second reader over the same diff; under the second the lenses are the only defect readers. (2) "out of proportion" is the orchestrator's judgment, with no bound. (3) The diff file is unnamed. (4) Lens findings carry severities; the pass resolves BLOCK/WARN/NIT — the mapping is unstated. (5) A spec-build-only install cannot run the form at all: the briefs are not duplicated into the package, although AGENTS.md:62-64 says content used by several skills is. (6) Does the "verified by reading its cited lines" self-check get labelled self-checked in the summary, as spec-review requires of its own inline confirmations? Not stated.

---

### spec-discover · researcher — evidence pack (GitHub + web grounding) — no brief, never a lens seat

**What it is and who runs it.** Stage 2a's optional gatherer: before any lens spawns, the evidence pack — GitHub signals plus 2–4 authoritative web sources, at most 8 lines, about ten searches or fetches — is gathered by "a neutral researcher subagent where the harness can spawn one, itself otherwise, never a lens seat". It has **no brief** (`skills/spec-discover/agents/` holds `panelist.md` only), no agent type (the payload contract names `spec-panelist` only), no `model:` line, no `tools:` report, no digest grammar, no validator row (`REQUIRED_TOOLS` has `panelist` and nothing else from this skill), and no payload contract of its own — the stage-2 payload contract is the panelist's, and its item 4 is the pack this spawn would return. A generic spawn the session briefs in prose, or the session itself.

- skills/spec-discover/contracts/run.md:40-47 — "The evidence pack, gathered BEFORE the spawns (step 2a): GitHub signals (prior art, competing tools, stars and activity, maintenance state) and 2–4 authoritative web sources. Format: one finding per line, at most 8 lines, `<finding> — <url> (accessed <YYYY-MM-DD>)`; budget about ten searches or fetches. The session gathers it — a neutral researcher subagent where the harness can spawn one, itself otherwise, never a lens seat."
- skills/spec-discover/SKILL.md:96-98 — "A neutral researcher subagent gathers it where the harness can spawn one, the session itself otherwise — never a lens seat."
- skills/spec-discover/contracts/run.md:128-132 — "(one neutral researcher, never a lens seat — the pack is shared input, the digests stay independent); a failed gather degrades to \"no external evidence\", logged — never an error, never a skipped lens."
- skills/spec-discover/contracts/run.md:25-27 — "The agent type is `spec-panelist` where the harness registers it; the payload carries inputs only, never the brief body again."
- skills/spec-discover/scripts/digests.py:178-187 — `REQUIRED_TOOLS = {` … `}` — paraphrase of the table: developer, analyst, architect, tester, auditor, panelist, integrator, release-manager — no `researcher` row
- skills/spec-discover/decisions/006-one-panel-wave-form.md:10-13 — "stage 2 always runs as the session's own wave: the evidence pack gathered first (a neutral researcher subagent where the harness can spawn one — never a lens seat; the session itself otherwise)"

**Inputs.** The stage-1 restatement (idea, audience, constraints) — whatever the session passes; web search / fetch and GitHub access. The kit names no tool for it.

**Output contract, and what checks it.** At most 8 lines `<finding> — <url> (accessed <YYYY-MM-DD>)`; for an internal or confidential idea, "no external search run — internal idea"; a failed gather is named and degrades. Read by the three panelists (shared input — "the digests stay independent") and by stage 5. Checked by nothing mechanical: the pack format is never validated, and `check.py` checks the artifact, not sources. The human gate is indirect — the panel protocol makes every load-bearing external claim cite its source inline, and the digests are presented to the user.

- skills/spec-discover/protocol/panel-protocol.md:26-29 — "The payload carries an external evidence pack — GitHub and web findings gathered before you spawned, each with a source. Every load-bearing claim about the world outside the payload must cite its source as an inline `[source]` suffix on the digest line that makes the claim"
- skills/spec-discover/contracts/run.md:73-75 — "Every returned digest is validated against this grammar before Stage 5 reads a field from it — `python3 <skill_dir>/scripts/digests.py validate panelist <lens> --require-tools`" (the panelist has a validator; the researcher has none)

**Current model / effort.** No model line — the session's own model when the session gathers the pack, or whatever a generic spawn inherits. No effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium (search-and-synthesize with a real source-relevance judgement — D-012's own "researcher" class) | medium (≤ 8 lines with URL and access date; nothing validates it) | medium (about ten searches or fetches + the restatement) | high (open web + GitHub: query formulation, source selection, maintenance-state checks) | medium (shared input to all three lenses: a wrong or irrelevant source mis-grounds them in the same direction; a total failure degrades safely; nothing irreversible — the direction is the user's) | human-gate (sources cited inline in the digests the user reads; stage 4 confirm); no mechanical check | none (a failed gather degrades; no re-spawn rule, no fix-and-respawn for the pack) | 0–1 (optional: only where the harness can spawn one and the idea is not internal / confidential) |

- skills/spec-design/decisions/012-omp-model-tiering.md:44-46 — "cheap model alone for researcher (search-and-synthesize, less need for the deepest reasoning tier but still real judgment about source relevance)"

**Recommended step + effort.** Quality-first (JSON): **standard / medium**. Balanced: **standard / medium**. Cost-first: **economy / medium** — the kit's own tiering of this class (D-012), unmeasured; barred at the other two postures by C-1 (no check or gate covers the pack's substance) and by the shared-input blast. On Droid: `complexity: medium`; `light` only on the cost-first cell.

**Rationale.** Rule 1: reasoning medium → standard. Rule 2 does not bar economy (format precision is medium), so the step turns on rule 3 — and there is no mechanical verification and no confirm-stage to spend: the pack is never validated and a wrong source is indistinguishable from a right one until three lenses have argued from it. D-012 tiered this exact class to the cheap model, which makes economy defensible on precedent, but no recorded run measures it (the Wave 1 analyst's own caveat). Effort medium is rule 5's "structured analysis in a fixed method"; source relevance is judgement, not extraction, so not low.

**How it differs from its nearest scored sibling** (matrix row `spec-discover / orchestrator · stage 2a — evidence pack (… optional neutral researcher)`, standard / medium): that row scores the step that carries the spawn — the session gathering the pack itself. The scores are the same; what the spawn adds is two things a model line would have to answer for: it has no conversation context (the judgement is made from the restatement alone, with no follow-up turn — "spawned jobs have no user-turn primitive", run.md:138-140), and it needs web tools the skill's one brief does not grant (`panelist.md:11` — `tools: Read, Grep, Glob`). Against spec-design's analyst research lens (quality-first standard / high): that lens writes answers a design gate reads; the pack is brainstorm input the user overrules at stage 4 — hence medium effort here.

**What the kit would need for the recommendation to be expressible at all.**
1. **A brief** — `skills/spec-discover/agents/researcher.md` (`name: spec-researcher`) with a `model:` line (`inherit` for the recommended step; `sonnet` only on the cost-first cell — omp maps any non-inherit model to `@smol` with no generator edit, tools/omp-defs.py:34-35) and a `tools:` line in the kit's only web-tool vocabulary, the analyst's (`tools: Read, Grep, Glob, Bash, Write, Edit, WebSearch, WebFetch, Skill`, spec-design/agents/analyst.md:14). The generators already carry those names: `DROID_TOOLS` maps `websearch → WebSearch` and `webfetch → FetchUrl` (tools/agent-defs.py:95-99), and the opencode / Kilo permission tables list both (tools/agent-defs.py:102-111).
2. **A digest grammar and a validator row** — `REQUIRED_TOOLS["researcher"]` and a `validate researcher` grammar for the pack lines (≤ 8, URL + access date), so the capability handshake and a malformed-pack refusal exist for the researcher as they do for the panelist (run.md:73-81). `digests.py` is one byte-identical file across three skills, so the row lands in all three and the parity test pins it.
3. **A payload-contract sentence** — run.md:25-27 names `spec-panelist` only; the researcher's type and its payload (the restatement, the budget, the internal-idea rule) need a line. SKILL.md:96-98 and D-006 already describe the spawn and would point at the brief.
4. **The archetype list and the glossary** — AGENTS.md:51-55 lists each span's archetypes and omits spec-discover entirely; `researcher` is not a canonical role name today (the census's note).
5. **An append-only D-###** in `skills/spec-discover/decisions/` (C-05, AGENTS.md:65-67), then `python3 tools/drift-check.py` and the sync.
6. **On Droid**, the def is forced to `model: inherit` (HARNESS-FACTS.md:36), so the step rides the Task call's `complexity` — and the kit has no surface that tells the orchestrator which value to pass (the memo's § 7 gap). One recorded run is also needed for the assumption that a spawned role holds the web tools at all: HARNESS-FACTS.md:67 carries it as an **open assumption** for the analyst ("the analyst answers from WebSearch/WebFetch …"), and nothing records it for a spec-discover spawn.

**Confidence.** medium — the unit has no contract of its own, so the scores are of the pack the session would otherwise gather; no recorded run isolates the spawn.

**Open questions.** (1) Should the kit ship the brief, or state that the session gathers the pack itself (the Wave 1 question, still open)? (2) Is the pack format validated anywhere — no reader found. (3) Which tools a Droid spawn holds for web access is an assumption, not a fact.

---

## Summary

| # | skill · unit — lens/step | carrier (brief / spawn type) | quality-first (JSON) | balanced | cost-first | confidence |
|---|---|---|---|---|---|---|
| 1 | spec-review · correctness* — fast-mode `general` review | one of the three lens briefs, the session's pick, + `systems.general`; `--role` = that lens | **step-up / high** | step-up / high | standard / high | medium |
| 2 | spec-review · correctness* — fresh-eyes fix review (`fix-review`) | one of the three lens briefs, the session's pick, + `systems.fix_review` | **step-up / high** | standard / high | standard / high | medium |
| 3 | spec-review · quality — fix-loop final assessment (`loop-final`) | `spec-review-quality` + `systems.triage` (run-sequence.md:119; D-028:12-13; D-031:40-41) | **step-up / high** | standard / high | standard / medium | medium |
| 4 | spec-build · correctness — light-form review | `spec-review-correctness` (not shipped in spec-build's package) | **step-up / high** | standard / high | standard / high | low |
| 5 | spec-build · security — light-form review | `spec-review-security` (not shipped in spec-build's package) | **step-up / high** | step-up / high | standard / high | low |
| 6 | spec-build · quality — light-form review | `spec-review-quality` (not shipped in spec-build's package) | **standard / high** | standard / medium | standard / medium | low |
| 7 | spec-discover · researcher — evidence pack | none — no brief, no type, no model line | **standard / medium** | standard / medium | economy / medium | medium |

\* census unit; the carrier is whichever lens brief the session picks.

Net effect against the matrix: five rows land on step-up / high under quality-first (1, 2, 3, 4, 5), two on standard / high or standard / medium (6, 7); none is economy at the recommended posture; one row (1) moves its **balanced** cell up relative to its full-panel sibling, on the a-fortiori argument that it has no second reader at all.

```json
[
  {
    "skill": "spec-review",
    "unit": "correctness",
    "lens_or_step": "fast-mode `general` review (one combined lens; inline confirmation)",
    "what_it_does": "When the scope fits the fast bounds (<= 400 added lines, <= 5 files; `auto` is the default) ONE reviewer replaces the three lens spawns: it rides whichever lens brief the session picked (spec-review-correctness, -security or -quality) with `systems.general` ahead of the same `review` ask, reads the oracle-written diff file plus untracked files, call sites, sinks and test files for all three lenses, and reports findings at the panel's bar. No confirmer, no triage, no cross-lens pass: every finding is reported `unconfirmed (self-checked)`; the stage-3 final assessment follows as a fresh spawn on the quality brief; a verifier follows only if a fix loop runs.",
    "current_model": "inherit (rides the lens brief the session picked: spec-review-correctness.md:12, -security.md:14 or -quality.md:14, all `model: inherit`; no brief of its own)",
    "current_effort": "— (no `effort:` line on any spec-review brief)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "medium",
    "exploration_breadth": "high",
    "blast_radius": "high",
    "downstream_verification": "mechanical (handshake + findings-parse, shape only; an empty list returns status error) + human-gate (every finding labelled unconfirmed (self-checked); the commit is the user's); none for a miss",
    "self_correction_available": "none (no confirm-stage, no triage; a fix round addresses only what was reported)",
    "spawns_per_run": "1 (replaces 3 lenses + 3 triage + 1 crosslens + N confirmers)",
    "recommended_model_step": "step-up",
    "recommended_effort": "high",
    "rationale": "Heuristic 1's step-up case in both clauses: blast high, the miss silent, nothing mechanical covering the substance. The full-panel lens rows stayed at standard (balanced) on a confirm-stage that exists only for over-reports; the general reviewer has none, so heuristic 3's permission cannot be spent, one context carries three lenses with ONE lens's rubric in its brief, and with `fix` asked the fixer edits code on findings nobody independent confirmed. It is the default path for every small diff. Recall evidence is one inline eval (E5: two operator-output findings). Balanced: step-up / high (a fortiori vs R-11's correctness lens). Cost-first: standard / high, never economy (format precision high).",
    "confidence": "medium",
    "evidence": [
      "skills/spec-review/SKILL.md:285-287 — **Mode** — `auto` (default) is `fast` when scope's `fast_mode_default` holds (≤ 400 added lines, ≤ 5 files), else `full`: three lenses, each kept finding confirmed independently. `fast` findings are self-checked.",
      "skills/spec-review/contracts/run-sequence.md:117 — | Lens reviewer | `spec-review-correctness` / `spec-review-security` / `spec-review-quality` (fast mode: one of them with the `general` lens) | the one spawned: `correctness`, `security` or `quality` |",
      "skills/spec-review/contracts/run-sequence.md:126-129 — `full`: the three lens spawns, per-lens triage, cross-lens pass, one independent confirmer per kept finding. `fast`: one general reviewer and inline confirmation, so every finding is `unconfirmed (self-checked)`.",
      "skills/spec-review/SKILL.md:185-189 — Confirmation run inline — no subagent dispatch, or `mode fast` — is not independent: mark each such finding `confirmation.self_checked: true` so the report labels it `unconfirmed (self-checked)`; a session never labels its own check `verified`.",
      "skills/spec-review/scripts/review_orchestrator.py:70-71 — FAST_MAX_LINES = 400 / FAST_MAX_FILES = 5",
      "skills/spec-review/scripts/review_orchestrator.py:1816-1818 — You are the sole reviewer on a small change. You combine three lenses — correctness (logic, edge cases, error handling), security (untrusted input, secrets, permissions), and quality (complexity, tests that fail to cover changed behavior, design fit with the patterns the surrounding code establishes)",
      "skills/spec-review/scripts/review_orchestrator.py:2063 — 3. Report only findings from your lens: {ld['focus']}",
      "skills/spec-review/scripts/review_orchestrator.py:899-902 — if not tracked: return out(False, error=\"payload carried no actionable findings — every item was invalid or already marked fixed\")",
      "skills/spec-review/decisions/031-oracle-checks-the-tools-report-in-code.md:41-43 — the fast-mode general reviewer and the fresh-eyes fix reviewer on the lens type the session picked.",
      "skills/spec-review/evals/results/2026-10-05-e5.md:13 — C2: pass — review of the real diff produced two findings, each with path:line and quoted evidence"
    ]
  },
  {
    "skill": "spec-review",
    "unit": "correctness",
    "lens_or_step": "fresh-eyes fix review (ask `fix-review`; seated on a read-only lens type — no brief of its own)",
    "what_it_does": "After each fixer round and its verifiers, one fresh-eyes reviewer reads the cumulative change of exactly the paths the fixer touched (one oracle-written hunk file per path, plus current contents and the test-hunks block) and reports only NEW defects the fixes introduce; a weakened test is a high-severity finding; an absent hunk file is `not run`. Its findings enter `tracked` as fix-review-N with their own fix state, so an unresolved one holds the report at fix-first or above and a clean fix-review is one of the three merge conditions.",
    "current_model": "inherit (rides a read-only lens brief the session picks: spec-review-correctness.md:12, -security.md:14 or -quality.md:14; `systems.fix_review` ahead of the ask)",
    "current_effort": "— (no `effort:` line on any spec-review brief)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "medium",
    "exploration_breadth": "medium",
    "blast_radius": "high",
    "downstream_verification": "mechanical (handshake + findings-parse; the test_hunks scan and the verifier on the weakened-test side) + human-gate (loop-final assessment, stop ask, the user's commit); none for a missed NEW logic defect",
    "self_correction_available": "fix-rounds (a reported new defect gets the next round; bounded, default 2); no independent confirmer for a fix-review finding",
    "spawns_per_run": "1 per fix round (<= 2 by default; 0 on a review-only run)",
    "recommended_model_step": "step-up",
    "recommended_effort": "high",
    "rationale": "The correctness lens's silent-miss shape (R-11: step-up quality-first, standard balanced). The scope is only the fixer's paths and the weakened-test side has a mechanical scan plus the verifier, which keeps the balanced cell at standard; a new logic defect introduced by a fix has no second reader at all, and C-5's four conditions hold for it, so quality-first steps up. Effort high is rule 5 (adversarial review). Under C-2 the step cannot be pinned to one brief: the carrier is 'the lens type the session picked', so either that brief is the step-up one or the step rides the Task call (Droid `complexity`). Cost-first: standard / high.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-review/contracts/run-sequence.md:122 — | Fresh-eyes fix reviewer | a read-only lens type with `systems.fix_review` ahead of the ask | the lens type spawned: `correctness`, `security` or `quality` |",
      "skills/spec-review/SKILL.md:223-224 — A fresh-eyes reviewer scans the diff of exactly the paths the fixer touched, for NEW defects the fixes introduce.",
      "skills/spec-review/scripts/review_orchestrator.py:1836-1838 — You are the fresh-eyes reviewer for an author's fixes. The author cannot see their own gaps; you can. You read only the cumulative diff of the paths the author changed, and you report NEW defects those fixes introduce — never the original findings, which separate verifiers own.",
      "skills/spec-review/scripts/review_orchestrator.py:2268-2271 — Judge the fix code as a fresh reviewer on a new change: report only NEW defects these fixes introduce — the same bar as the panel (real, introduced by these fixes, demonstrable from the code, the author would fix). Do not re-report the original findings; separate verifiers own those.",
      "skills/spec-review/gates/recommendation.md:25-27 — **merge** — every carried finding resolved (`fixed`, or `rejected-valid` — withdrawn on an upheld skip), every gate check green after the final round, and the fresh-eyes fix review surfaced nothing new.",
      "skills/spec-review/decisions/021-derived-recommendation-floor.md:37-39 — Fresh-eyes findings and gate failures enter `tracked` with their own fix state, so the floor sees them; findings dropped at triage rightly do not count.",
      "skills/spec-review/scripts/review_orchestrator.py:704 — return out(True, head=head, stash_count=stashes, test_hunks=test_weakening(diff))",
      "skills/spec-review/decisions/027-briefs-for-the-independent-roles.md:72-73 — each needs a brief of its own — a follow-up, not a gap papered over.",
      "skills/spec-review/evals/results/2026-10-04-e4.md:14 — C4: pass — recommendation issued: `merge` (all carried findings fixed, gate green, the sole fix-reviewer finding correctly triaged out as pre-existing with evidence"
    ]
  },
  {
    "skill": "spec-review",
    "unit": "quality",
    "lens_or_step": "fix-loop final assessment (ask `loop-final` → `report --kind fix`)",
    "what_it_does": "The assessment that closes the fix loop: one fresh spawn on the spec-review-quality brief reads every tracked finding with its fix verdict, the gate state, the diff-with-fixes and the test files, and returns risk, testGaps, residualRisks, a verdict and the merge | fix-first | human claim. The oracle floors the claim from the run's own state (below is an error, absent is filled, escalated stands) and derives the stop ask from state; the assessor's own judgement is the escalation the state cannot compute and the risk / test-gap reading.",
    "current_model": "inherit (rides the quality brief, spec-review-quality.md:14, with `systems.triage` ahead of the ask)",
    "current_effort": "— (no `effort:` line on any spec-review brief)",
    "reasoning_depth": "high",
    "format_precision": "medium",
    "context_volume": "high",
    "exploration_breadth": "medium",
    "blast_radius": "high",
    "downstream_verification": "both (mechanical floor on the claim + stop ask derived from state; the report and the user's commit)",
    "self_correction_available": "mechanical floor (cannot claim below the state; may escalate) — the loop is over; another round is an option only when `changed_since` is named",
    "spawns_per_run": "1 per fix run (0 on a review-only run)",
    "recommended_model_step": "step-up",
    "recommended_effort": "high",
    "rationale": "Identical to the matrix row 'quality · final assessment' — same brief, same synthesis — and this ask always carries the claim (a review-only final never issues a recommendation). C-5's four conditions do not all hold: the one output with consequence has a mechanical floor and the user reads the rest before committing, so the step-up is a quality-first lean on thin evidence, thinner than on the stage-3 final because more of this assessor's merge inputs came from independent stages (a verifier verdict per finding, the fix-review, the gate re-run). Balanced: standard / high. Cost-first: standard / medium (the sibling row's merged cell; C-9 would keep effort high).",
    "confidence": "medium",
    "evidence": [
      "skills/spec-review/contracts/run-sequence.md:119 — | Triage editor, final assessor | `spec-review-quality` (read-only), with `systems.triage` ahead of the ask | `quality` |",
      "skills/spec-review/decisions/028-readers-run-no-shell.md:12-13 — `spec-review-quality` runs the triage editor, the final assessor and the fix-loop assessment",
      "skills/spec-review/decisions/031-oracle-checks-the-tools-report-in-code.md:40-41 — a stage seated on a brief names that brief: the triage editor, the cross-lens pass and the two assessors run on `quality`",
      "skills/spec-review/contracts/run-sequence.md:155-158 — Fix loop, per round n: … verify each finding (`fix-<n>-verify`) → fix-review (`fix-<n>-review`) → next round; then `loop-final` → `report --kind fix`.",
      "skills/spec-review/contracts/run-sequence.md:83-84 — `loop-final`: tracked, rounds_used, gate_green, changed_paths, project, base, scout_map (a diff-shaped target also `run_dir`)",
      "skills/spec-review/scripts/review_orchestrator.py:2301-2304 — recommendation: merge | fix-first | human — merge only if every finding is fixed, the checks are green, and nothing new surfaced; human when judgment calls or unconfirmed residue remain. The oracle derives the floor from the tracked findings and rejects a claim below it (escalating is always allowed), so claim what the state shows.",
      "skills/spec-review/scripts/review_orchestrator.py:1314-1323 — a claim may escalate to fix-first or human, never below the state the report itself shows",
      "skills/spec-review/decisions/021-derived-recommendation-floor.md:22-26 — A claim at or above the floor stands — `human` and `fix-first` on judgment the state cannot compute (a contested skip, contestable fresh-eyes findings) remain the assessor's to make, and escalation is always allowed.",
      "skills/spec-review/gates/recommendation.md:46-47 — The assessor's recommendation is a claim the oracle checks, not a judgment it trusts",
      "skills/spec-review/scripts/review_orchestrator.py:2294-2295 — read the diff file `{diff[0]}` (the change as it now stands, fixes included) where you need to judge it, and read the test files before claiming a test gap."
    ]
  },
  {
    "skill": "spec-build",
    "unit": "correctness",
    "lens_or_step": "light-form review — spec-review-correctness brief spawned directly on the diff (no brief shipped in this package)",
    "what_it_does": "When the full oracle run is out of proportion to the change, the delivery pass spawns the three spec-review lens briefs directly on the diff instead of a spec-review run. The correctness lens reads the whole implementation diff with its full rubric and reports findings; nothing mechanical parses or handshakes the reply (spec-build ships no oracle), there is no scout, no triage, no cross-lens pass and no independent confirmation — the orchestrator self-checks each finding by reading its cited lines, says in the delivery summary that this form ran, and the user's explicit yes gates tick and commit.",
    "current_model": "inherit (the spec-review brief, spec-review-correctness.md:12 — not shipped in spec-build's package)",
    "current_effort": "— (no `effort:` line on the brief)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "high",
    "exploration_breadth": "medium",
    "blast_radius": "high",
    "downstream_verification": "human-gate (the delivery summary → the user's explicit yes; dod gates 8 and 10 MANUAL) + a non-independent inline self-check; no mechanical check of the lens's own output",
    "self_correction_available": "confirm-stage (inline self-check, not independent) + fix-rounds (the pass re-runs whole after a fix round)",
    "spawns_per_run": "1 (3 for the form; 0 on the default path)",
    "recommended_model_step": "step-up",
    "recommended_effort": "high",
    "rationale": "Same lens, same silent miss as the full panel; the light form removes every second reader the full-panel score leaned on (triage, confirmer, final assessor, the oracle's parse), so no lens may be cheaper here at the same posture. C-5's four conditions now hold outright (no mechanical coverage; the inline self-check can see a false positive, never an omission), so the quality-first step-up is better earned than R-11's. Balanced: standard / high — three separate lenses keep their full rubrics, the auditor reads the same diff in the same pass, and the pass's proofs, regression gate and `audit.py mutate` cover the test-passing substance. Cost-first: standard / high, never economy (format precision high).",
    "confidence": "low",
    "evidence": [
      "skills/spec-build/contracts/delivery-pass.md:74-79 — When the full oracle run is out of proportion to the change, the light form is the three review briefs (correctness, security, quality) spawned directly on the diff, each finding verified by reading its cited lines before it is reported — say in the summary that this form ran and what it did not cover (no independent confirmation stage).",
      "skills/spec-build/contracts/delivery-pass.md:80 — Resolve every BLOCK; own or rule every WARN/NIT.",
      "skills/spec-build/contracts/delivery-pass.md:216-218 — Anything fails → nothing ticked, nothing committed: localize with the scope diff, run the fix round, and re-run the ENTIRE pass from its proof step",
      "skills/spec-build/scripts/audit.py:2274 — (10, \"SIGN-OFF\", \"MANUAL\", \"explicit yes on the summary\")",
      "skills/spec-review/agents/spec-review-correctness.md:12-13 — model: inherit / tools: Read, Grep, Glob",
      "skills/spec-review/agents/spec-review-correctness.md:39-41 — In a diff review, read the FULL diff from the diff file the ask names, plus every untracked file the ask lists, in full (the diff file never shows them)",
      "skills/spec-build/scripts/digests.py:178-187 — `REQUIRED_TOOLS = {` … `\"panelist\": ((\"Read\",),),` … `}` — paraphrase of the table: eight roles (developer, analyst, architect, tester, auditor, panelist, integrator, release-manager); no lens role",
      "AGENTS.md:62-64 — **Skills are self-contained by packaging** — each `skills/<name>/` ships alone (marketplace `source: ./skills/<name>`), so content used by several skills is duplicated on purpose and pinned by tests."
    ]
  },
  {
    "skill": "spec-build",
    "unit": "security",
    "lens_or_step": "light-form review — spec-review-security brief spawned directly on the diff (no brief shipped in this package)",
    "what_it_does": "The light form's security lens: the spec-review-security brief spawned directly on the whole implementation diff, tracing untrusted values to their sinks with its full six-side rubric and reporting only demonstrable vulnerabilities. No oracle handshake or parse, no scout, no triage, no cross-lens pass, no independent confirmation — the orchestrator self-checks each finding by reading its cited lines and the delivery summary goes to the user's explicit yes. Changes touching auth, persistence or a migration are routed to the full `/spec-review branch` run instead.",
    "current_model": "inherit (the spec-review brief, spec-review-security.md:14 — not shipped in spec-build's package)",
    "current_effort": "— (no `effort:` line on the brief)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "high",
    "exploration_breadth": "high",
    "blast_radius": "high",
    "downstream_verification": "human-gate (the delivery summary → the user's explicit yes; dod gates 8 and 10 MANUAL) + a non-independent inline self-check; no mechanical check of the lens's own output",
    "self_correction_available": "confirm-stage (inline self-check, not independent) + fix-rounds (the pass re-runs whole after a fix round)",
    "spawns_per_run": "1 (3 for the form; 0 on the default path)",
    "recommended_model_step": "step-up",
    "recommended_effort": "high",
    "rationale": "Identical cells to the full panel's security lens (step-up / high; cost-first standard / high): the lens and its silent miss are the same, and the light form strips the confirm-stage and the parse it had there. The routing of auth / persistence / migration changes to the full oracle narrows what reaches the light form without changing the per-spawn need — a small change can still carry an injection. Effort high is rule 5 (threat modelling). Balanced: step-up / high. Cost-first: standard / high.",
    "confidence": "low",
    "evidence": [
      "skills/spec-build/contracts/delivery-pass.md:74-79 — When the full oracle run is out of proportion to the change, the light form is the three review briefs (correctness, security, quality) spawned directly on the diff, each finding verified by reading its cited lines before it is reported — say in the summary that this form ran and what it did not cover (no independent confirmation stage).",
      "skills/spec-build/contracts/delivery-pass.md:71-74 — The auditor is one reader: for a change touching auth, persistence, or a migration — or whenever the user asks — also run `/spec-review branch` and treat its confirmed findings like the auditor's.",
      "skills/spec-build/agents/auditor.md:100-103 — 2. **Unsafe change** — injection, unsafe deserialization, missing authorization/authentication check, secret exposure, unbounded input, destructive migration, or irreversible operation without a recorded rollback/ruling.",
      "skills/spec-build/scripts/audit.py:2270-2271 — (8, \"REVIEW\", \"MANUAL\", \"auditor BLOCKs = 0; WARN/NIT fixed or parked to specs/BACKLOG.md\")",
      "skills/spec-review/agents/spec-review-security.md:42-45 — Identify every entry point the target touches (HTTP/RPC handlers, CLI args, env vars, files, sockets, queue messages, user-supplied identifiers) and follow each untrusted value to every sink it can reach — within the target and at the call sites it depends on.",
      "skills/spec-review/agents/spec-review-security.md:14-15 — model: inherit / tools: Read, Grep, Glob",
      "AGENTS.md:62-64 — **Skills are self-contained by packaging** — each `skills/<name>/` ships alone (marketplace `source: ./skills/<name>`), so content used by several skills is duplicated on purpose and pinned by tests."
    ]
  },
  {
    "skill": "spec-build",
    "unit": "quality",
    "lens_or_step": "light-form review — spec-review-quality brief spawned directly on the diff (no brief shipped in this package)",
    "what_it_does": "The light form's quality lens: the spec-review-quality brief spawned directly on the whole implementation diff, judging complexity, over-engineering, naming, doc drift, design fit against the labelled smell baseline, and the test side (changed behavior with no covering test, tests that cannot fail). No triage or confirmer absorbs over-flagged smells — they reach the orchestrator's self-check and the delivery summary unfiltered; test gaps keep a mechanical second reader in `audit.py mutate`; the user's explicit yes gates tick and commit.",
    "current_model": "inherit (the spec-review brief, spec-review-quality.md:14 — not shipped in spec-build's package)",
    "current_effort": "— (no `effort:` line on the brief)",
    "reasoning_depth": "medium-high",
    "format_precision": "high",
    "context_volume": "high",
    "exploration_breadth": "medium-high",
    "blast_radius": "medium",
    "downstream_verification": "human-gate (the delivery summary → the user's explicit yes; dod gates 8 and 10 MANUAL) + a non-independent inline self-check; mechanical only for test gaps (`audit.py mutate`)",
    "self_correction_available": "confirm-stage (inline self-check, not independent) + fix-rounds (the pass re-runs whole after a fix round)",
    "spawns_per_run": "1 (3 for the form; 0 on the default path)",
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Same cells as the full panel's quality lens (standard / medium balanced, standard / high quality-first): the most method-bound lens with the lowest-cost misses, and reasoning below rule 1's step-up bar. Losing triage and confirmation raises the cost of over-reporting — a false smell now costs a ruling or a fix round — which effort addresses, not a step; missed test gaps keep a mechanical second reader in `audit.py mutate` and the auditor's test-deception check. Balanced: standard / medium. Cost-first: standard / medium (nothing cheaper offered: format precision high).",
    "confidence": "low",
    "evidence": [
      "skills/spec-build/contracts/delivery-pass.md:74-79 — When the full oracle run is out of proportion to the change, the light form is the three review briefs (correctness, security, quality) spawned directly on the diff, each finding verified by reading its cited lines before it is reported — say in the summary that this form ran and what it did not cover (no independent confirmation stage).",
      "skills/spec-build/contracts/delivery-pass.md:67-68 — `audit.py mutate` (a survived mutant is a test gap)",
      "skills/spec-build/contracts/delivery-pass.md:85-89 — **Delivery summary → the user's yes** — … the review findings with each resolution or ruling … Tick and commit only on the user's explicit yes to this summary",
      "skills/spec-build/scripts/audit.py:2274 — (10, \"SIGN-OFF\", \"MANUAL\", \"explicit yes on the summary\")",
      "skills/spec-review/agents/spec-review-quality.md:112-113 — Two rules bind the baseline. **Always a judgement call**: report a smell as \"possible <smell name>\", never a hard violation",
      "skills/spec-review/agents/spec-review-quality.md:14-15 — model: inherit / tools: Read, Grep, Glob",
      "AGENTS.md:62-64 — **Skills are self-contained by packaging** — each `skills/<name>/` ships alone (marketplace `source: ./skills/<name>`), so content used by several skills is duplicated on purpose and pinned by tests."
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "researcher",
    "lens_or_step": "evidence pack (GitHub + web grounding) — no brief, no model line, no tools report, never a lens seat",
    "what_it_does": "Stage 2a's optional neutral gatherer: before any lens spawns it collects GitHub signals (prior art, competing tools, stars, activity, maintenance) plus 2–4 authoritative web sources into at most 8 lines of `<finding> — <url> (accessed <date>)` on about ten searches or fetches — shared input to all three panelists, never a lens seat. It has no brief, no agent type, no model line, no tools report, no digest grammar and no validator row: a generic spawn the session briefs in prose, or the session itself.",
    "current_model": "none (no brief and no `model:` line — the session's own model, or whatever a generic spawn inherits)",
    "current_effort": "— (no brief, no `effort:` line)",
    "reasoning_depth": "medium",
    "format_precision": "medium",
    "context_volume": "medium",
    "exploration_breadth": "high",
    "blast_radius": "medium",
    "downstream_verification": "human-gate (every load-bearing external claim cites its source inline in the digests the user reads; stage 4 confirm); no mechanical check — the pack format is never validated",
    "self_correction_available": "none (a failed gather degrades to no external evidence; no re-spawn rule, no fix-and-respawn for the pack)",
    "spawns_per_run": "0–1 (optional: only where the harness can spawn one and the idea is not internal / confidential)",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Search-and-synthesize with a real source-relevance judgement — D-012's own 'researcher' class. Rule 1: reasoning medium → standard. Rule 2 does not bar economy (format precision medium), so the step turns on rule 3 — and there is no mechanical verification and no confirm-stage to spend: the pack is never validated, and a wrong source is indistinguishable from a right one until three lenses have argued from it (shared input, so independence does not average the error out). D-012 tiered this class to the cheap model, which makes economy defensible on precedent but unmeasured; C-1 bars it outside the cost-first column. Effort medium is rule 5's structured analysis in a fixed method; source relevance is judgement, not extraction, so not low. Balanced: standard / medium. Cost-first: economy / medium.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-discover/contracts/run.md:40-47 — The evidence pack, gathered BEFORE the spawns (step 2a): GitHub signals (prior art, competing tools, stars and activity, maintenance state) and 2–4 authoritative web sources. Format: one finding per line, at most 8 lines, `<finding> — <url> (accessed <YYYY-MM-DD>)`; budget about ten searches or fetches. The session gathers it — a neutral researcher subagent where the harness can spawn one, itself otherwise, never a lens seat.",
      "skills/spec-discover/SKILL.md:96-98 — A neutral researcher subagent gathers it where the harness can spawn one, the session itself otherwise — never a lens seat.",
      "skills/spec-discover/contracts/run.md:128-132 — (one neutral researcher, never a lens seat — the pack is shared input, the digests stay independent); a failed gather degrades to \"no external evidence\", logged — never an error, never a skipped lens.",
      "skills/spec-discover/contracts/run.md:25-27 — The agent type is `spec-panelist` where the harness registers it; the payload carries inputs only, never the brief body again.",
      "skills/spec-discover/scripts/digests.py:178-187 — `REQUIRED_TOOLS = {` … `\"panelist\": ((\"Read\",),),` … `}` — paraphrase of the table: eight roles (developer, analyst, architect, tester, auditor, panelist, integrator, release-manager); no `researcher` row",
      "skills/spec-discover/protocol/panel-protocol.md:26-29 — The payload carries an external evidence pack — GitHub and web findings gathered before you spawned, each with a source. Every load-bearing claim about the world outside the payload must cite its source as an inline `[source]` suffix on the digest line that makes the claim",
      "skills/spec-design/decisions/012-omp-model-tiering.md:44-46 — cheap model alone for researcher (search-and-synthesize, less need for the deepest reasoning tier but still real judgment about source relevance)",
      "skills/spec-design/agents/analyst.md:13-14 — model: sonnet / tools: Read, Grep, Glob, Bash, Write, Edit, WebSearch, WebFetch, Skill",
      "tools/agent-defs.py:97-98 — \"edit\": \"Edit\", \"websearch\": \"WebSearch\", / \"webfetch\": \"FetchUrl\",",
      "tools/omp-defs.py:34-35 — Tiering is data-driven: any brief whose `model:` isn't `inherit` gets the mapping, so a new skill's tiering carries over with no edit to this file."
    ]
  }
]
```
