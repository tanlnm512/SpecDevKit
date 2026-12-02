# spec-build — task inventory and model/effort evidence

Repo root for every path below: `/Users/lnmtan/Projects/others/SpecDevKit/`. Quotes are verbatim; `path:line — "quote"`. Where a claim is not quoted it is labelled **(guess)**.

Ladder used throughout (the kit's own, D-052): **economy** = the cheap alias (`sonnet` → omp `@smol`) · **standard** = `inherit` (the session's model) · **frontier** = one model step up (`<model>+1`, the round-4 token). Effort: low · medium · high. No brief in this skill carries an `effort:` line (`rg -n 'effort' skills/spec-build/agents` → nothing; `tools/tests/test_omp_defs.py:122` — "no archetype carries `effort:`; thinking depth stays the harness default").

## 1. What the skill does and how it spawns

- Span: `execute` → `tick-commit` (SKILL.md:79-82 — "The frontier is the only scheduler: compute, run the ready wave, recompute, repeat — bounded to the execute span's nodes (execute, tick-commit). ... Unattended runs are safe only on this span (no gate ahead until tick-commit)").
- Two archetypes ship (SKILL.md:305-313): **developer** (`agents/developer.md`, `spec-developer`, `model: sonnet`) — one task per spawn; **auditor** (`agents/auditor.md`, `spec-auditor`, `model: inherit`, read-only) — implementation-diff mode, once per delivery pass.
- Wave shape: `graph.py --emit-spawns --span execute` writes one `implementer-T###.md` per runnable task (file-disjoint) → `mark.py claim --wave` → spawn all in ONE message (or `Mode: fast`: the session implements inline) → validate digests → `mark.py land` (runs the task's scoped proofs) / `release` / `fail --evidence` → recompute. Fix rounds ≤ 4 per task; rounds 1–3 on the brief's model, round 4 on a model step up (SKILL.md:228-237).
- Payload = `# Spawn payload` header (spec_dir/repo/skill_dir, `Model:` line on round 4 only) + the `tools:` ask + the filled input (task entry verbatim, acceptance commands, fix evidence ≤200 lines) + the brief body (frontmatter stripped; omitted under `--native-agents` except round 4) + `protocol/shared-protocol.md` (auditor exempt) + `## Digest file` (graph.py:1686-1795). Sizes: developer body 14,450 chars (9,176 hand-written + 5,274 generated rules/budgets), protocol 4,009 chars.
- Then ONE delivery pass (contracts/delivery-pass.md): proofs → regression → scope/clean/verifiers/mutate/block/dod + the auditor → delivery summary → the user's yes → `tick.py` → C1 → C2 (`Status: done`, retro) → close. "Anything fails → nothing ticked, nothing committed" (delivery-pass.md:230-231).
- Every developer output passes four mechanical gates before anything is read: digest schema (D-054), `tools:` handshake (D-056/D-061), ledger-vouched provenance (D-055/D-071/D-072), and scoped proofs at `land` (D-039). The auditor's findings have none (dod gate 8 is MANUAL).

## 2. Units

### orchestrator — execute wave dispatch + the re-brief round

**What it does** · preflight (`audit.py preflight`; "A NO-GO is the user's to settle" SKILL.md:132) → emit → `mark.py claim --wave` → spawn the wave (or inline under `Mode: fast`) → validate each digest → route typed deviations (append a D-### to tech-spec.md; widen `Touches:`; `release` to `/spec-design`) → `mark.py land` (which re-runs the task's acceptance commands) → on red: write the evidence file verbatim, `mark.py fail --evidence --digest`, re-emit, claim, spawn; read the same-signature signal from round 2; honour the round-4 `Model:` line.
**Inputs/payload** · SKILL.md (20.6 KB) + contracts on demand (execution.md 7.9 KB, delivery-pass.md 13.8 KB); the emit's lines (payloads, claim line, `deferred:`/`shares`/`evidence missing`/holds); every digest of the wave; `notes/T###.md` on a re-brief; `audit.py proofs` output for a failed task.
**Output contract** · markers only through `mark.py` (D-039); D-### appended to tech-spec.md; `--resolution "<what closed it>"` on landing a round (em dash / line break refused, D-068 §3); the spawn calls themselves; `--harness` on every emit/claim.
**Current** · session model (`inherit`), no effort line (the orchestrator is the session; no brief).

| rubric | score | note |
|---|---|---|
| reasoning_depth | medium | scripted method; judgement in deviation routing, D-### rulings, "rulings not stalls" |
| format_precision | medium | mark.py refuses every wrong shape; `--resolution` grammar; evidence digest verbatim |
| context_volume | medium-high | one session holds SKILL.md + contracts + all digests + run state across N waves |
| exploration_breadth | low-medium | reads digests/notes/proofs output; not the code (except on resume) |
| blast_radius | medium | a mis-typed route burns fix rounds (D-043); markers are mechanical |
| downstream_verification | mechanical | `digests.py` schema, mark.py transition refusals, land's proofs, emit's `evidence missing` |
| self_correction_available | fix-rounds + confirm-stage | next emit/land surfaces a mis-step; the pass re-runs whole |
| spawns_per_run | 1 session × N waves | default 30 spawns / 120 min per run (SKILL.md:90-91) |

**Evidence**
- skills/spec-build/SKILL.md:157-158 — "Spawn exactly the emitted payloads in ONE message — one developer each; deferred and chained tasks come up on a later emit."
- skills/spec-build/SKILL.md:162-164 — "Collect digests. Validate each against its schema before reading anything from it (protocol/shared-protocol.md); a malformed digest goes back to the same developer."
- skills/spec-build/SKILL.md:166-171 — "A TYPED deviation names its route: `scope:<paths>` → widen that task's `Touches:` under the D-### and re-emit it (no fix round — the work was never wrong); `spec-defect:<why>` → `mark.py release` and route to `/spec-design` (no fix round, no stronger model — a retry of a wrong task fails again); `other:` → the D-### ruling alone, as before."
- skills/spec-build/SKILL.md:186-189 — "No per-task gate, no per-phase stop, no commit while implementing. **Rulings, not stalls**: a mid-execution conflict gets a D-### ruling (what, why, cost if wrong) and the wave keeps moving; stop and ask only for an irreversible or destructive operation"
- skills/spec-build/SKILL.md:211-213 — "`mark.py fail <spec> T### --evidence <file> --digest "<line>"` — mark.py refuses a digest that is not copied verbatim from the evidence file"
- skills/spec-build/SKILL.md:215-218 — "Put the evidence in a file first — the failing command and its output verbatim, never a summary"
- skills/spec-build/contracts/execution.md:27 — "a hand-written `--resolution` holding an em dash or a line break is refused"
- skills/spec-build/decisions/043-typed-deviations.md:5 — "A wrong task could burn fix rounds 1–3 before the round-3 plan-suspicion doctrine caught it"
- skills/spec-build/scripts/graph.py:1975 — "— fix round 4: runs one model step above the developer brief's model"
**Recommended** · **standard (inherit) + medium effort**.
**Rationale** · The wave loop is a fixed method with real routing judgement (D-043's three types; D-### rulings written into a docset file). Every state transition is mechanically refused if wrong (D-039), so the model step is the session's own and effort stays medium; the re-brief round differs in inputs (evidence, same-signature signal) but not in method or recommendation.
**Confidence** · high.
**Open questions** · (1) On Droid the orchestrator's own effort is the session's; no per-step effort exists. (2) `Mode: fast` makes this unit also the developer (D-066: "the implementer and the orchestrator are the same context, so a task's self-report is no longer independent of the session that lands it").

### orchestrator — fix-cap adjudication and consequential-stop asks

**What it does** · at `(fix 5/5)` (and at every ruling a gate waits on) compose the D-050 ask in five parts — what stopped, why it matters (risk level), 2–4 options with consequences, a recommendation only when D-044's same-signature evidence picks one, what the yes covers — through the structured question tool where one exists; wait.
**Inputs** · `notes/T###.md` (every round's `$ <command>` + output), the task's marker line, `mark.py fail`'s `same-signature:` line, the `[watch: …]` suffix.
**Output contract** · the ask (human-facing, templated by delivery-pass.md:177-192); the chosen option → `mark.py drop --decision D-###` / defer / route to `/spec-design`.
**Current** · session model; no effort line.

| rubric | score | note |
|---|---|---|
| reasoning_depth | medium | wrong / isolated / load-bearing is a classification from evidence |
| format_precision | medium-high | five ordered parts; "An unanswered ask is not an answer" |
| context_volume | medium | one task's round history + the plan's dependency edges |
| exploration_breadth | low-medium | notes + task.md + dependents |
| blast_radius | medium-high | decides what lands; "isolated" delivers the rest without the task |
| downstream_verification | human-gate | the owner answers |
| self_correction_available | none beyond the gate | the engine "never re-spawns it" |
| spawns_per_run | ≤1 per task at cap | rare |

**Evidence**
- skills/spec-build/contracts/delivery-pass.md:172-174 — "A consequential stop is one whose next move is the owner's judgment, not an edit: a task at the fix cap, a review that hands a decision over, a ruling a gate waits on."
- skills/spec-build/contracts/delivery-pass.md:185-187 — "Recommendation: only when a rule or the evidence picks one option. Name it and the reason. Otherwise the line reads `No recommendation: <why this is the owner's call>`."
- skills/spec-build/contracts/delivery-pass.md:197 — "An unanswered ask is not an answer: stop and wait"
- skills/spec-build/contracts/execution.md:71-75 — "**Same-signature (D-044)**: each round's evidence names its failing command; when the SAME command fails 3 consecutive rounds, `mark.py fail` says so ... a repeated signature means another round, or a stronger model, re-runs the same failing command."
- skills/spec-build/contracts/execution.md:68 — "**load-bearing**, re-plan, and that as the reason; otherwise it reads"
**Recommended** · **standard + medium effort**.
**Rationale** · A structured ask inside a fixed format whose judgement is the owner's; the recommendation rule is keyed to evidence, not taste. Nothing mechanical backstops a badly framed ask, so effort does not drop to low; the human gate keeps the step at standard.
**Confidence** · high.
**Open questions** · none material.

### orchestrator — the delivery pass (proofs, regression gate, scope diff, cleanliness sweep, implementation-diff review dispatch, DoD scorecard, delivery block, summary)

**What it does** · delivery-pass.md steps 1–4: `audit.py proofs --run`; `audit.py regression` (base fairness, D-048); `scope`/`clean`/`verifiers`/`mutate`/`block`/`dod`; `--emit-spawns` prepares `reviewer-diff.md` + `reviewer-diff.patch` and the auditor is spawned; trace each red to a task; draft the delivery block; resolve every BLOCK, own or rule every WARN/NIT; present the summary and wait for the yes.
**Inputs/payload** · every instrument's output (dod alone runs check.py, the live proofs, regression, scope and hygiene — audit.py:2142-2148), the auditor's findings, the docset, the whole diff.
**Output contract** · the delivery block (parsed by dod gates 1, 11–14: `- Proof: TC-### — <ruling>`, `- Hygiene:`, `- Verifier:`, `- Regression:`, `- Rollback:`, `- Docs impact:` — delivery-pass.md:120-166); the summary (human); the yes/no.
**Current** · session model; no effort line.

| rubric | score | note |
|---|---|---|
| reasoning_depth | high | cross-document synthesis + root-cause diagnosis ("localize with the scope diff") |
| format_precision | high | block lines are parser-exact; `audit.py block` drafts them |
| context_volume | high | whole-plan diff + every instrument + docset |
| exploration_breadth | medium | the diff and the files a failure points at |
| blast_radius | high | the summary is what the user says yes to |
| downstream_verification | both | dod (15 gates, mechanical) + the human gate (gate 10 SIGN-OFF) |
| self_correction_available | confirm-stage | the user's yes; a fix round re-runs the ENTIRE pass |
| spawns_per_run | 1 auditor (+ re-runs after a fix round) | |

**Evidence**
- skills/spec-build/contracts/delivery-pass.md:13-16 — "**Proofs** — `scripts/audit.py proofs <spec-dir> --run`: every TC pass condition green, fresh in this session ... MANUAL TCs stay yours; a flaky rerun is a finding — a waived flake is a lying green."
- skills/spec-build/contracts/delivery-pass.md:67-68 — "`audit.py mutate` (a survived mutant is a test gap), `audit.py dod` (the scorecard), and the read-only auditor in implementation-diff mode"
- skills/spec-build/contracts/delivery-pass.md:80 — "Resolve every BLOCK; own or rule every WARN/NIT."
- skills/spec-build/contracts/delivery-pass.md:85-89 — "**Delivery summary → the user's yes** — present the proof and regression results, the `deps:` lines (a new dependency is never silent), the review findings with each resolution or ruling, what will be parked, every D-###, every irreversible change, the docs impact, and the files changed. Tick and commit only on the user's explicit yes to this summary"
- skills/spec-build/contracts/delivery-pass.md:159 — "- `- Proof: TC-### — <ruling>` — one per proof the environment cannot run"
- skills/spec-build/scripts/audit.py:2270-2274 — "(8, "REVIEW", "MANUAL", "auditor BLOCKs = 0; WARN/NIT fixed or parked to specs/BACKLOG.md"), (9, "RULINGS", "MANUAL", "every D-### surfaced in the delivery summary"), (10, "SIGN-OFF", "MANUAL", "explicit yes on the summary"),"
- skills/spec-build/scripts/audit.py:164-165 — "block  — drafts the delivery block the dod gates 1 and 11-14 read"
- skills/spec-build/contracts/delivery-pass.md:230-232 — "Anything fails → nothing ticked, nothing committed: localize with the scope diff, run the fix round, and re-run the ENTIRE pass from its proof step"
**Recommended** · **standard + high effort**.
**Rationale** · Heuristic 5: cross-document synthesis and root-cause diagnosis = high effort. Heuristic 1: reasoning high and blast high, but downstream is mechanical (dod) AND a human gate, so the step stays standard; frontier is not earned. This is the orchestrator's heaviest single step and the one a cheap session is most likely to rubber-stamp.
**Confidence** · high.
**Open questions** · Whether the summary composition for auth/persistence/migration changes (where delivery-pass.md:72-74 already asks for `/spec-review branch`) deserves a frontier session — no evidence either way **(guess)**.

### orchestrator — tick, C1, C2, `Status: done`, retro, archive

**What it does** · `tick.py --note 'T### :: <proof>' --park '<item> :: <source>'`; stage C1 by path (code + tests + ticked task list, message scoped `(<spec-name>)`); set `pass` on Verified cells; write `Delivered: commit @ <C1>`, the block, `Status: done`, INDEX, `retro.py`; stage C2 by path (never `spawns/`); `archive.sh` on request (its move is one more commit, asked first).
**Inputs** · the green pass; `audit.py scope`'s path list; proofs output for the notes.
**Output contract** · tick notes (`tick.py` validates `T### :: <proof>` and refuses partial application — tick.py:9-13); commit shape check.py reads on the delivered docset; `audit.py archived`.
**Current** · session model; no effort line.

| rubric | score | note |
|---|---|---|
| reasoning_depth | low-medium | mechanical with by-path discipline |
| format_precision | high | notes, scope, `Delivered:` line, Verified cells, never `spawns/` |
| context_volume | medium | scope list + proofs output + status holder |
| exploration_breadth | low | git status / scope list |
| blast_radius | high | commits (local; push is `/spec-ship`) |
| downstream_verification | both | check.py + archive.sh refusal + `audit.py archived`; the yes precedes |
| self_correction_available | human-gate | yes before tick/commit |
| spawns_per_run | 1 | |

**Evidence**
- skills/spec-build/contracts/delivery-pass.md:98-100 — "**C1 — the implementation commit**: code + tests + ticked task.md together, its message scoped `(<spec-name>)` — scope attributes commits by it. Stage by path, never `git add -A` or `git add .`"
- skills/spec-build/contracts/delivery-pass.md:103 — "before C2 lands, set `pass` on each all-green phase's Verified cell"
- skills/spec-build/contracts/delivery-pass.md:114 — "Never `spawns/`: emitted payloads and the auditor's diff patch, regenerable and not a record."
- skills/spec-build/scripts/tick.py:4-5 — "Ticks `- [ ] T###` entries to `- [x]`, inserts one `done <date> — <proof>` sub-line per ticked task"
- skills/spec-build/scripts/tick.py:9-11 — "The full prospective text — ticks, done-lines, and burndown — is computed and validated before any write."
- skills/spec-build/observations/rule-ledger.md:22 — "| Commits are staged by path; `spawns/` is never staged | contracts/delivery-pass.md steps 7–8 | prose |"
- skills/spec-build/observations/rule-ledger.md:18 — "| Tick and commit only on the user's yes to the delivery summary | contracts/delivery-pass.md step 5 | prose |"
**Recommended** · **standard + medium effort**.
**Rationale** · Heuristic 4: a commit is a semi-irreversible record; the human gate lowers but never removes "at least standard + medium". `tick.py` makes the tick mechanical; the by-path staging and the `spawns/` exclusion are prose only (rule-ledger).
**Confidence** · high.
**Open questions** · open-items #19 (archive.sh refuses without `Status: done` at full tier while C2 never writes it) forces an amend-and-recommit path that is pure orchestrator improvisation today.

### orchestrator — converge (re-ground, `audit.py converge`, appended tasks)

**What it does** · after a re-ground — which is spec-design's `--repair tech` payload and is refused from this package — run `audit.py converge` to list NEW GAP / REGRESSED § Code state items, and turn each into a task entry with the next free T-ID.
**Inputs** · tech-spec.md § Code state (current vs committed), task.md.
**Output contract** · task entries (parser-exact: T-ID, FR citation, burndown) — check.py reads them.
**Current** · session model; no effort line. Not part of the delivery pass (D-026 keeps the mode; delivery-pass.md never calls it).

| rubric | score | note |
|---|---|---|
| reasoning_depth | medium | item → task with a correct FR citation |
| format_precision | high | task.md is parser-exact (D-016's own argument) |
| context_volume | medium | tech-spec + task.md |
| exploration_breadth | medium | the code area each gap names |
| blast_radius | medium | tasks appended to a docset; check.py catches shape |
| downstream_verification | mechanical | check.py |
| self_correction_available | fix-rounds / check.py | |
| spawns_per_run | 0–1 (no agent spawn) | |

**Evidence**
- skills/spec-build/scripts/audit.py:132-135 — "converge — diffs specs/<name>/tech-spec.md § Code state against its last committed version ... run this AFTER re-grounding in place (`graph.py --emit-spawns --repair tech`), never before."
- skills/spec-build/scripts/audit.py:142-143 — "the orchestrator turns each into a task (next free T-ID via `check.py --next-ids`) instead of the drift going unnoticed."
- skills/spec-build/scripts/graph.py:1546-1547 — "`--repair {node}`: this package ({SKILL_NAME}) does not ship {missing} — run the repair from {owner}`"
- skills/spec-build/decisions/026-no-audit-gates.md:33 — "keeps scope/clean/proofs/dod/converge/archived and loses `pre-execute` and `evidence`"
- skills/spec-design/decisions/016-round-one-cheap-tier.md:27 — "checks already police mechanically: a drifted T-ID or burndown row fails `check.py` before anything downstream reads task.md"
**Recommended** · **standard + medium effort** (heuristic 2: format_precision high ⇒ at least standard).
**Rationale** · Authoring task entries is the task-breaker's format (D-012's "every token of instruction-following matters for a doc a mechanical checker then parses"), done by the session. Rare, never spawned, bounded by check.py.
**Confidence** · medium — the flow's ownership is split across two skills and no test pins the "appended task" half.
**Open questions** · Does converge belong to spec-build at all (SKILL.md:46 — "never authors a doc")? The re-ground half is spec-design's; the task-append half contradicts the skill's own charter **(reading, not a decision)**.

### orchestrator — run-budget stop

**What it does** · read `AWAITING HUMAN: run budget — <what> used <n> of <n>` (or the wave-refusal variant), relay it with its two ways on, and re-enter with `--budget-spawns N` / `--budget-minutes N` or `0` only on the owner's word.
**Inputs/output** · the engine's own lines; the owner's answer. **Current** · session model.

| rubric | score |
|---|---|
| reasoning_depth | low |
| format_precision | low |
| context_volume | low |
| exploration_breadth | none |
| blast_radius | low-medium (lifting a budget spends; the owner's call) |
| downstream_verification | human-gate |
| self_correction_available | none needed |
| spawns_per_run | ≤1 |

**Evidence**
- skills/spec-build/decisions/059-run-budgets.md:25-28 — "**The refusal is the run's own line.** `AWAITING HUMAN: run budget — <what> used <n> of <n>`, with why it matters and the two ways on ... the first line `graph.py --run` parks on, built by the same function"
- skills/spec-build/decisions/059-run-budgets.md:23 — "Tokens are not a budget: no harness reports them to the kit."
- skills/spec-build/SKILL.md:90-93 — "Two run budgets bound it — 30 spawns and 120 minutes by default ... a spent one parks `AWAITING HUMAN: run budget — <what> used <n> of <n>` before the wave"
**Recommended** · **standard + low effort**.
**Rationale** · The engine composes the stop; the session relays and waits. Effort low because nothing is diagnosed; the human gate is the whole check.
**Confidence** · high.

### orchestrator — worktree-isolation landing (`--isolate worktree`)

**What it does** · `mark.py land` runs the proofs in the task's worktree, checks the main tree against the cut (D-070), `git apply --check`s the delta, merges into the working tree only, records what it merged; on a refusal, settle by hand and land again, or `release` (which discards the worktree with the work).
**Inputs** · the refusal lines (conflicting paths, both trees), `.spec-kit/landed/<spec>.json`. **Output** · the merge, or a hand-settled tree. **Current** · session model. Opt-in (D-058 §6).

| rubric | score |
|---|---|
| reasoning_depth | low (happy path) → medium (refusal path) |
| format_precision | low |
| context_volume | medium |
| exploration_breadth | low-medium |
| blast_radius | medium-high — `release` destroys the work; a hand-settled merge can lose edits |
| downstream_verification | mechanical (D-058 §5, D-070 refusals) + human-gate for the destructive move |
| self_correction_available | fix-rounds (land again) |
| spawns_per_run | per isolated task |

**Evidence**
- skills/spec-build/SKILL.md:114-120 — "It refuses while the main tree holds an uncommitted change made there since the cut that this spec's landings did not merge — work its proofs never ran on. ... the task stays claimed and its worktree stays until you settle the tree by hand and land again, or `release` — which discards the worktree with the work."
- skills/spec-build/decisions/070-land-refuses-a-main-tree-its-proofs-never-ran-on.md:11 — "**With a worktree present, `land` refuses before the proofs while the main tree holds an uncommitted change its proofs never saw — exit 1, nothing written, the task stays claimed, the worktree stays.**"
- skills/spec-build/decisions/058-opt-in-worktree-per-task.md:47 — "**A delta the main tree will not take clean is refused — exit 1, nothing written.**"
- skills/spec-build/SKILL.md:188-191 — "stop and ask only for an irreversible or destructive operation"
**Recommended** · **standard + medium effort**.
**Rationale** · Heuristic 4 (a destructive option is on the table) with the refusals doing the checking; medium rather than low because the refusal path is a git merge by hand with uncommitted work at stake.
**Confidence** · medium-high.
**Open questions** · Nothing verifies that the orchestrator asks before `release` (rule-ledger has no row for it).

### orchestrator — resume / orphan settlement

**What it does** · same invocation; for each `(in-progress)` claim read the digest column → `land` / `release` / re-emit; no digest → read `git status` + `git diff` of the Touches files, re-run the acceptance commands, `land --digest "<the developer's digest line>"` or `release --reason "orphan: <what the diff shows>"`; never reset the tree.
**Inputs** · `--explain execute` (orphan flags with claim age and run id), the diff, proofs output. **Output** · markers via mark.py. **Current** · session model.

| rubric | score |
|---|---|
| reasoning_depth | medium (judge a diff against its task) |
| format_precision | medium (the `--digest` line verbatim; the release reason) |
| context_volume | medium |
| exploration_breadth | medium (diff + acceptance commands) |
| blast_radius | medium (land re-runs proofs; release leaves partial edits in the shared tree) |
| downstream_verification | mechanical (land's proofs) + human (orphans are a consequential stop) |
| self_correction_available | fix-rounds |
| spawns_per_run | ≤1 per interrupted run |

**Evidence**
- skills/spec-build/SKILL.md:40-41 — "**Resume** — a session killed mid-execute: the same invocation, then `contracts/execution.md` § Resume — the markers in task.md are the whole state."
- skills/spec-build/contracts/execution.md:100-102 — "1. Read `git status` and `git diff -- <the task's Touches files>` to see what the dead developer left. 2. Re-run the task's acceptance commands. Green, and the diff is the task → `mark.py land <spec> T### --digest "<the developer's digest line>"`."
- skills/spec-build/contracts/execution.md:106-107 — "its partial edits stay in the tree for that developer to continue — never reset the tree to clean up."
- skills/spec-build/contracts/delivery-pass.md:203-204 — "an orphaned claim the owner must settle (the resume path's orphan flags — land, release or drop judged from the diff)"
**Recommended** · **standard + medium effort**.
**Rationale** · A judgement over a diff inside a scripted path, mechanically backed by land's proofs; medium effort.
**Confidence** · high.

### developer — fresh implement of one task (round 1)

**What it does** · read the task entry, its FR/NFR, tech-spec's area and § Code state; work-type handling (bugfix/hotfix: regression test FIRST, red for the bug's reason, recorded under `## Regression test (red before fix)`); smallest change; reuse-before-writing; breaking changes (find every caller; AST codemod; out-of-scope callers → deviation); no debris; stay inside `Touches:`; run the acceptance commands after the final write (self-check reruns: 2); never commit/tick/move the tree; return the digest + commit-line; write the digest file as the final action.
**Inputs/payload** · header + `tools:` ask + task entry verbatim + acceptance commands + repo conventions/CONSTITUTION + brief body (14.4 KB) + shared protocol (4 KB); then spec.md FR/NFR, tech-spec area, Code state, the task's files and their callers.
**Output contract** · code + tests inside `Touches:`; `digest: task <T###> · status <implemented|already-satisfied|blocked:why> · files <n> · commit-line <suggested line> · deviation <none | scope:<paths> | spec-defect:<why> | other:<summary needing D-###>> · note <none | acceptance command red outside my files: command — file>`; digest file at `specs/<name>/digests/wave-<N>/implementer-T###.md`, first line `tools:`.
**Current** · `model: sonnet` (developer.md:10); no effort line.

| rubric | score | note |
|---|---|---|
| reasoning_depth | medium | structured method with reuse/breaking-change/deviation judgement; tasks are "commit-sized by construction" (D-016) |
| format_precision | high | strictest digest grammar in the kit + tools first line + digest-file path + note heading (dod gate 13) |
| context_volume | medium | ~18.5 KB payload + docset area + the task's files/callers |
| exploration_breadth | medium | the task's area (grep for helpers, find callers) |
| blast_radius | high | code in the shared tree, uncommitted, beside wave-mates |
| downstream_verification | mechanical (dense, immediate) | schema (D-054) → handshake (D-056/D-061) → provenance (D-055/D-071/D-072) → scoped proofs at `land` (D-039) → the pass (proofs, regression, scope, clean, verifiers, dod) → auditor → the yes |
| self_correction_available | fix-rounds (4) + self-check reruns (2) + confirm-stage | |
| spawns_per_run | N (one per task; the multiplier — default budget 30/run) | |

**Evidence**
- skills/spec-build/agents/developer.md:10 — "model: sonnet"
- skills/spec-build/agents/developer.md:20-21 — "**Mission**: Execute exactly ONE task from task.md — implementation only."
- skills/spec-build/agents/developer.md:92-93 — "1. Read the task entry, the FR/NFR it cites, tech-spec.md's relevant area, and its § Code state evidence."
- skills/spec-build/agents/developer.md:107-109 — "4. **Reuse before writing**: grep the task's area for an existing utility/helper before adding a new one — reuse only on a clean fit; a near-match bent to fit is worse than a small duplicate."
- skills/spec-build/agents/developer.md:117-118 — "5. **Breaking changes**: an in-repo-only interface changes atomically — every caller updated in this task"
- skills/spec-build/agents/developer.md:135-137 — "7. Stay inside the task's `Touches:` set + tests. If satisfying the requirement genuinely requires touching something outside that scope, don't improvise — report it as a TYPED deviation"
- skills/spec-build/agents/developer.md:77-81 — "Run them AFTER your final file write — the digest must describe the final tree. A red command is not a hand-off: fix what it names and re-run it, up to your self-check reruns (§ Budgets — 2)"
- skills/spec-build/agents/developer.md:159 — "`digest: task <T###> · status <implemented|already-satisfied|blocked:why> · files <n> · commit-line <suggested line> · deviation <none | scope:<paths> | spec-defect:<why> | other:<summary needing D-###>> · note <none | acceptance command red outside my files: command — file>`"
- skills/spec-build/scripts/digests.py:108-111 — `"developer": {None: (("task", TASK), ("status", STATUS), ("files", INT), ("commit-line", TEXT), ("deviation", DEVIATION), ("note", NOTE))},`
- skills/spec-build/scripts/digests.py:178-179 — `REQUIRED_TOOLS = { "developer": (("Write", "Edit"), ("Bash",)),`
- skills/spec-build/decisions/054-strict-digest-schemas.md:24 — "every key present, in order, no unknown key, every value of its kind"
- skills/spec-build/decisions/054-strict-digest-schemas.md:47-48 — "to the same agent and the spawn re-runs; it burns no fix round and changes no status."
- skills/spec-build/scripts/mark.py:659-660 — "refused: no auto proof ran for {task_id} — land needs at least one runnable acceptance command green"
- skills/spec-build/contracts/execution.md:26 — "| `(in-progress)` | digest `implemented` or `already-satisfied`, and `audit.py proofs <spec> --run --task T###` is green | `mark.py land <spec> T###` — an `unverified` digest (no `wave` or `claim` row records it, nothing vouches it) is refused like a malformed one"
- skills/spec-build/observations/rule-ledger.md:19-20 — "| The developer touches nothing under `specs/` beyond its own task note | agents/developer.md | prose — the brief says frontmatter cannot scope paths |" / "| The developer never commits and never moves the tree | agents/developer.md | prose |"
- skills/spec-design/decisions/016-round-one-cheap-tier.md:11-12 — "**Decision**: `agents/spec-task-breaker.md` and `agents/spec-implementer.md` change `model: inherit` -> `model: sonnet`."
- skills/spec-design/decisions/016-round-one-cheap-tier.md:20-22 — "they are the volume roles. A spec spawns the authoring wave once, but execute spawns one implementer per task and re-briefs up to five rounds per task — the implementer is the multiplier the 15×-a-solo-pass estimate is mostly made of."
- skills/spec-design/decisions/016-round-one-cheap-tier.md:39-40 — "A cheap-tier implementer that passes round 1 (the common case — tasks are commit-sized by construction) costs the cheap rate"
- skills/spec-design/decisions/016-round-one-cheap-tier.md:51-53 — "Both roles' outputs remain behind the same mechanical gates they were behind at the flagship tier; the tier changes the odds on already-guarded failure modes, not the modes."
- skills/spec-build/observations/open-items.md:14-16 — "**Scratch-only eval corpus** — accepted limitation: the recorded results for e4–e6 ... all ran in scratch repos; no real-repo execution run is recorded yet."
**Recommended** · **standard (inherit) + medium effort** (balanced). **Cost-first: economy (`sonnet`) + medium — today's line.** **Quality-first: standard + high** (and frontier + high for `Type: bugfix | hotfix` tasks and tasks touching auth, persistence or a migration, where delivery-pass.md:72-74 already asks for `/spec-review branch` too).
**Rationale** · Heuristic 1 (reasoning medium → standard) and heuristic 2 (format_precision high ⇒ "never economy") both land on standard; heuristic 3's one-step-cheaper permission is real here — the gates are dense, immediate (at `land`, not at the pass) and cheap to retry (a malformed digest is a re-spawn, no round burned). I spend it on evidence rather than taste: D-016 priced the cheap tier on a two-rung step-up ("rounds 4–5 go to a fresh implementer one tier up", 016:35) that D-051 cut to one round; the format load has grown since (D-040 digest file, D-043 typed deviations, D-054 schema, D-061 tools-first-line); and no eval or ledger row records a round-1 pass rate by model. Effort medium = authoring inside a fixed method.
**Confidence** · medium.
**Open questions** · (1) The ledger now records the request model per digest (D-055) — a round-1 `land`-rate comparison economy vs standard is one reader away (`plans/intents/model-scorecard/intent.md`); until it exists the two variants are equally evidence-free. (2) On Droid `sonnet` maps to Task `complexity: light` (spec-design D-017:21-23) — the step is a spawn-call argument there, not a def line.

### developer — fix rounds 2–3 (re-brief with the failure digest)

**What it does** · same brief, plus: the round's evidence embedded verbatim from `notes/T###.md` (≤200 lines, newest last), the round history sub-lines, `- Rounds: four rounds spawn, the fifth failure stops — this is round <n>`, and from round 2 the same-signature rule (with the command named when the trailing run ≥ 2). Diagnose why the acceptance command is red, fix, re-run; may append what it tried to the same note; never rewrite it.
**Inputs/payload** · round-1 payload + evidence + the prior attempt's edits already in the tree (or in the worktree under isolation). **Output contract** · as round 1 + the note append. **Current** · the brief's model (`sonnet`) — "Rounds 1–3 run on the brief's model" (SKILL.md:228); no effort line.

| rubric | score | note |
|---|---|---|
| reasoning_depth | high | root-cause diagnosis from a failing command + output + the prior diff |
| format_precision | high | same digest; `## Fix round n` headings and `$ <command>` lines are read by `failure_signature_run` |
| context_volume | medium-high | payload + ≤200-line note tail + the failed attempt's diff in the tree |
| exploration_breadth | medium-high | the failing area and its callers |
| blast_radius | high | code; each round costs a spawn; round 3 failing → plan repair |
| downstream_verification | mechanical (land's proofs) + advisory same-signature watch | |
| self_correction_available | fix-rounds (remaining) + self-check | |
| spawns_per_run | ≤2 per failed task | |

**Evidence**
- skills/spec-build/SKILL.md:228-229 — "Four rounds spawn, the fifth failure stops. Rounds 1–3 run on the brief's model."
- skills/spec-build/SKILL.md:222-224 — "Re-emit, `mark.py claim` the fresh wave, and spawn. Continue the same developer if the harness can message a finished agent; otherwise a fresh spawn — the payload carries the note and the evidence either way."
- skills/spec-build/scripts/graph.py:1418 — `head = f"- Fix round {entry.fix_round}"`
- skills/spec-build/scripts/graph.py:362 — "FIX_NOTE_LINE_CAP = 200"
- skills/spec-build/agents/developer.md:80-86 — "5. On a fix round: the failure evidence that opened it and any prior attempts, embedded verbatim from `specs/<name>/notes/T###.md`. ... either way the embedded evidence is the whole story — never rely on memory of an earlier attempt."
- skills/spec-build/agents/developer.md:225-226 — "The developer may append what it tried to the same note: its one exception to "never touch specs/"."
- skills/spec-build/decisions/044-same-failure-signature.md:36-37 — "The tier-up round (round 4) is spared for failures that actually vary, which is the only kind a stronger model can hold."
- skills/spec-build/decisions/066-a-fix-round-payload-states-the-rounds-and-the-signature-rule.md:5-7 — "The developer's own payload carried the round history and never the rule"
**Recommended** · **standard + high effort**.
**Rationale** · Heuristic 5: root-cause diagnosis = high effort. Heuristic 1: reasoning high but downstream is mechanical (land re-runs the proofs) → standard, not frontier. This is the ladder's weak link today: a task that already failed once at the cheap tier is diagnosed twice more at the cheap tier before the step up, because the engine gives rounds 1–3 one model — the brief's.
**Confidence** · high on the scores; medium on implementability (see open questions).
**Open questions** · (1) The kit cannot express "round 1 economy, rounds 2–3 standard" without either moving the brief to `inherit` (which also moves round 1) or adding a `Model:` line from round 2 — an engine change (graph.py `MODEL_STEP_ROUND`, spec-design D-068/D-087). (2) Should round 3 — the "suspects the plan" round — step up too? D-044 says a repeated signature means the plan, not the model; a varying signature at round 3 is the one case a stronger model helps.

### developer — round 4 (the model step)

**What it does** · the same fix-round method on the fourth failure; payload header carries `- Model: this round runs one model step above the developer brief's model — fix round 4, the last round that spawns, after rounds 1–3 came back wrong at that model: four rounds spawn, the fifth failure stops`; under `--native-agents` the payload alone keeps the brief (for route (ii)).
**Inputs/payload** · three rounds of evidence in the note, the accumulated diff. **Output** · as round 1. **Current** · the brief's model + a `Model:` line that is "prose to the orchestrator" (D-051); no effort line.

| rubric | score |
|---|---|
| reasoning_depth | high |
| format_precision | high |
| context_volume | high |
| exploration_breadth | high |
| blast_radius | high (the last attempt before the cap) |
| downstream_verification | mechanical (land's proofs) + human (fix-cap adjudication) |
| self_correction_available | none left — "the last round that spawns" |
| spawns_per_run | ≤1 per task; rare |

**Evidence**
- skills/spec-build/SKILL.md:234-237 — "Round 3 failing suspects the plan: repair the area's tech/tasks docs through `/spec-design` before round 4 — the last round that spawns — which goes to a fresh developer one model step up; its payload's `Model:` line says so."
- skills/spec-build/scripts/graph.py:306-311 — "MODEL_STEP_ROUND = 4" / "- Model: this round runs one model step above the developer brief's model — fix round 4, the last round that spawns, after rounds 1–3 came back wrong at that model: four rounds spawn, the fifth failure stops"
- skills/spec-build/scripts/graph.py:1578-1580 — "MODEL_STEP_SUFFIX = "+1"" / "return model + MODEL_STEP_SUFFIX if model_step(item) else model"
- skills/spec-build/decisions/051-fix-cap-is-four-attempts-and-a-stop-marker.md:60-62 — "The `Model:` line is prose to the orchestrator: nothing mechanical verifies which model answered"
- skills/spec-build/decisions/052-model-step-replaces-the-model-tier.md:19-21 — "**A model's strength is a `model step`.** ... The kit names no model id; each harness dialect maps the brief's model its own way."
- skills/spec-build/SKILL.md:242-244 — "Where the harness offers no stronger model — or `Mode: fast` has you implementing inline — say so in your run output instead of silently taking the round on the same model."
- HARNESS-FACTS.md:78 — "No runner on any harness resolves `<model>+1`"
- skills/spec-build/tests/test_execute_gates.py:1175 — `["sonnet+1"], r.stdout + r.stderr)`
**Recommended** · **frontier (`<model>+1`) + high effort** — matches the kit's own rule.
**Rationale** · The one unit where the rubric's frontier condition is met by design: three failures at the brief's model, no self-correction left, a human adjudication behind it. Nothing verifies the step happened (D-051 §Consequences; HARNESS-FACTS open assumptions per harness, lines 70–78).
**Confidence** · high on the recommendation.
**Open questions** · On omp the step is `@smol` → "the alias one step above `@smol`", which nothing names; on Droid it is Task `complexity: heavy` on the session's model; on Claude Code the spawn-time override is unverified; Codex/Gemini/zcode have route (ii) alone. If the brief moves to `inherit`, `<model>+1` is relative to the session model — undefined on omp (no `@smol` rung above `inherit`).

### developer — final-action digest file write (in-spawn step)

**What it does** · write the digest, exactly as returned, to `specs/<name>/digests/wave-<N>/implementer-T###.md` as the FINAL action; first line `tools: <the tools you actually hold, comma-separated>` with nothing before it; under worktree isolation, in the MAIN tree's spec dir, not the worktree's copy.
**Output contract** · schema-valid file, tools report first, no ` · ` in a tool name. **Current** · rides the spawn (brief model).

| rubric | score |
|---|---|
| reasoning_depth | low (transcription) |
| format_precision | high |
| context_volume | low |
| exploration_breadth | none |
| blast_radius | low-medium (a wrong file = re-spawn; a file in the worktree copy = "none on file" → re-spawn) |
| downstream_verification | mechanical: schema, handshake, provenance sweep, `land` refusals |
| self_correction_available | re-spawn (no fix round) |
| spawns_per_run | part of every developer spawn |

**Evidence**
- skills/spec-build/agents/developer.md:162-164 — "write the digest there verbatim as your FINAL action (spec-build D-040)"
- skills/spec-build/scripts/graph.py:1790-1795 — "Write your digest, exactly as returned, to `{spec_dir}/digests/wave-{wave}/{stem}.md` as your final action — it survives whatever happens to this session, and the orchestrator lands, releases and resumes from that file (spec-build D-040)."
- skills/spec-build/scripts/graph.py:346-349 — "The first line of your reply — and, when your payload names a digest file, of that file, above the `digest:` line — is `tools: <the tools you actually hold, comma-separated>`."
- skills/spec-build/protocol/shared-protocol.md:22-25 — "Your reply opens with one line, and so does your digest file, above its `digest:` line: `tools: <the tools you actually hold, comma-separated>`. It is the literal first line, with nothing before it"
- skills/spec-build/decisions/061-a-forged-tools-report-is-a-malformed-digest.md:24-25 — "**A report that is not the file's first line is no report.** The file then fails the handshake like one that carries none"
- skills/spec-build/decisions/064-an-isolated-digest-is-read-from-the-main-tree.md:11-12 — "**`land` reads the digest where the payload says to write it** — `<spec_dir>/digests/wave-<N>/implementer-T###.md` under the main tree"
**Recommended** · **n/a — inseparable: rides the spawn's step.** Alone it would need only **economy + low**.
**Rationale** · Pure transcription with a mechanical refusal on every slip (D-054/D-056/D-061/D-064), and the refusal costs a re-spawn, not a round. It cannot be spawned separately, so its recommendation is the spawn's; it is listed because it is the step where a cheap model most plausibly slips.
**Confidence** · high.

### developer — blocked / typed-deviation reporting (in-spawn step)

**What it does** · classify: `blocked:why` (undo own edits by path, leave no half-done work) vs `deviation scope:<paths>` (needs files outside `Touches:`) vs `spec-defect:<why>` (the task itself is wrong) vs `other:<summary needing D-###>`; a red command in a wave-mate's file goes in `note`, not fixed.
**Output contract** · typed values parsed by regex (STATUS / DEVIATION / NOTE kinds); `land` routes by `deviation_kind`. **Current** · rides the spawn.

| rubric | score |
|---|---|
| reasoning_depth | medium (the classification decides the route) |
| format_precision | high (typed values) |
| context_volume | low-medium |
| exploration_breadth | low |
| blast_radius | medium (a wrong type = a wrong route: a fix round burned, or scope improvised) |
| downstream_verification | mechanical for the TYPE (schema + land's routing); human for the D-### ruling; none for "undo by path" |
| self_correction_available | re-spawn / ruling |
| spawns_per_run | ≤1 per task, when it happens |

**Evidence**
- skills/spec-build/agents/developer.md:53-55 — "Genuinely blocked (missing dependency, contradicts Code state evidence) → undo your own edits and report `blocked:why` — do not leave half-done work behind."
- skills/spec-build/agents/developer.md:62-64 — "An acceptance command that fails only because of a file outside your `Touches:` set is not yours to fix — the file belongs to a wave-mate or to another task."
- skills/spec-build/scripts/digests.py:69-74 — `DEVIATION = _kind("`none`, `scope:<paths>`, `spec-defect:<why>` or `other:<summary>`", r"none|(?P<kind>scope|spec-defect|other):\s*\S.*")`
- skills/spec-build/decisions/043-typed-deviations.md:3-5 — "the orchestrator read prose to decide whether a deviation meant "the file scope is too small", "the task itself is wrong", or "I made a judgment call" — three different routes, one field"
- skills/spec-build/decisions/043-typed-deviations.md:33-34 — "`spec-defect:` → `mark.py release` and route to `/spec-design` — no fix round, no higher tier; a stronger model re-implements a wrong task just as wrongly"
- skills/spec-build/scripts/mark.py:622-624 — "a blocked digest is not a landing: `mark.py release` the task and {route}"
- skills/spec-build/observations/rule-ledger.md:19 — "| The developer touches nothing under `specs/` beyond its own task note | agents/developer.md | prose — the brief says frontmatter cannot scope paths |"
**Recommended** · **n/a — inseparable: rides the spawn's step.** Alone it would want **standard + medium**.
**Rationale** · D-043's whole point is that the type routes the task; a `spec-defect` mis-typed as `other:` burns the ladder D-043 built to spare. The "undo by path, never move the tree" half is prose only. This is the second reason (after rounds 2–3) the developer brief wants a standard step.
**Confidence** · medium-high.

### auditor — implementation-diff review (delivery pass)

**What it does** · read `reviewer-diff.patch` (the complete final diff since the approval base, header listing untracked files to Read in full) against task.md, tech-spec.md (incl. § Code state), test.md, CONSTITUTION, for all seven checks (implementation drift, unsafe change, test deception, over-promised acceptance, scope-creep/over-build, interface drift, maintenance debt); numbered findings, each exactly `BLOCK | WARN | NIT · <file> · "<verbatim quote>" · <suggested fix>`, ≤20 lines; digest `digest: BLOCK <n> · WARN <n> · NIT <n> · worst <one line>` whose counts must match the findings listed.
**Inputs/payload** · header + `tools:` ask + `- Mode: implementation-diff`, base SHA, patch path, plan-side truth pointers, work type, FR list + the brief body (5.7 KB); no shared protocol (exempt). Tools: Read, Grep, Glob — no shell, no git, no Write. **Output contract** · the findings (conversation-only digest; no file). **Current** · `model: inherit` (auditor.md:13); no effort line.

| rubric | score | note |
|---|---|---|
| reasoning_depth | high | adversarial judgement; "nothing re-checks the checker" (D-016) |
| format_precision | medium-high | exact finding grammar; counts must match (D-062) |
| context_volume | high | the whole diff + untracked files in full + four docs |
| exploration_breadth | medium | the diff and the files it cites (Read/Grep only) |
| blast_radius | high | a missed BLOCK lands after the user's yes; a false BLOCK costs a fix round |
| downstream_verification | human-gate only | dod gate 8 REVIEW is MANUAL; optional `/spec-review branch` |
| self_correction_available | confirm-stage (the yes; a fix round on BLOCK) | |
| spawns_per_run | 1 per pass (+1 per re-run after a fix round) | |

**Evidence**
- skills/spec-build/agents/auditor.md:13 — "model: inherit"
- skills/spec-build/agents/auditor.md:4-10 — "Adversarial review agent in two modes. ... implementation-diff mode (spec-build, before tick/delivery) reads the final diff against the recorded contract. Reports what check.py structurally cannot see ... Writes NOTHING: the findings list is the entire deliverable."
- skills/spec-build/agents/auditor.md:38 — "You run solo, outside a wave: no peer, no `protocol/shared-protocol.md`."
- skills/spec-build/agents/auditor.md:49-53 — "the base SHA and the path of `reviewer-diff.patch`, the complete final diff written beside your payload — you hold no shell and run no git. Its header lists the untracked files the diff omits: Read each in full"
- skills/spec-build/agents/auditor.md:87-93 — "**Implementation-diff mode** — read `reviewer-diff.patch` ... and review it against task.md, tech-spec.md, test.md, and specs/CONSTITUTION.md ... for all seven checks of the numbered list. On a `**Type**: bugfix | hotfix` spec, a diff with no regression test that exercises the reported failure is a BLOCK."
- skills/spec-build/agents/auditor.md:100-106 — "2. **Unsafe change** — injection, unsafe deserialization, missing authorization/authentication check, secret exposure ... 3. **Test deception** — tests that mock the asserted behavior, pin current defects, ignore failure paths"
- skills/spec-build/agents/auditor.md:122-124 — "Output format — numbered findings, each exactly: `BLOCK | WARN | NIT · <file> · "<verbatim quote>" · <suggested fix>`"
- skills/spec-build/agents/auditor.md:135 — "Unsure between BLOCK and WARN? Choose WARN and say why"
- skills/spec-build/scripts/audit.py:2270 — `(8, "REVIEW", "MANUAL",`
- skills/spec-design/decisions/016-round-one-cheap-tier.md:15-17 — "`spec-reviewer` stays locked at `inherit` — adversarial judgment is the one role with no mechanical backstop (its findings are the deliverable; nothing re-checks the checker)"
- skills/spec-build/contracts/delivery-pass.md:71-74 — "The auditor is one reader: for a change touching auth, persistence, or a migration — or whenever the user asks — also run `/spec-review branch` and treat its confirmed findings like the auditor's."
- tools/tests/test_omp_defs.py:97-102 — "test_tiered_set_matches_decisions_012_and_016 ... self.assertEqual(tiered, {"spec-analyst", "spec-developer"})"
**Recommended** · **standard (inherit) + high effort**.
**Rationale** · Heuristic 1's frontier condition is technically met (reasoning high, blast high, downstream NOT mechanical) but heuristic 3's "bias the cheap side to recall" already places the cheap side on the developer; the auditor is the confirm-stage and D-016 locked it at `inherit` for exactly this reason. Effort high = adversarial review / threat modelling (check 2). Today the model is right and the effort is unsaid.
**Confidence** · high.
**Open questions** · Quality-first = **frontier + high** for diffs touching auth, persistence or a migration (where the contract already adds `/spec-review branch`); the brief itself says "Choose WARN and say why" when unsure — recall over precision, as a confirm-stage should.

### auditor — "converge mode"

**Finding: no such mode exists.** The auditor has exactly two modes — `contract` (spec-design) and `implementation-diff` (spec-build) (auditor.md:4 — "Adversarial review agent in two modes."; auditor.md:26 and :87). `audit.py converge` is a script mode that diffs § Code state against its committed version (audit.py:132-141) and follows a re-ground that is spec-design's `--repair tech` payload — refused from this package (graph.py:1546-1547). No auditor is spawned for converge; the orchestrator unit above covers it. Scores n/a; recommendation n/a.

## 3. Skill-level summary

| unit | lens/step | reasoning | precision | blast | downstream check | today (model/effort) | balanced recommendation | cost-first variant | quality-first variant | confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| orchestrator | execute wave dispatch + re-brief round | medium | medium | medium | mechanical (mark.py, schema, land proofs) | session / — | standard / medium | | | high |
| orchestrator | fix-cap adjudication, consequential-stop asks | medium | medium-high | medium-high | human-gate | session / — | standard / medium | | | high |
| orchestrator | delivery pass (proofs → summary) | high | high | high | both (dod + the yes) | session / — | standard / high | | | high |
| orchestrator | tick, C1, C2, Status: done, archive | low-medium | high | high | both (check.py, archive.sh + the yes) | session / — | standard / medium | | | high |
| orchestrator | converge (`audit.py converge`, appended tasks) | medium | high | medium | mechanical (check.py) | session / — | standard / medium | | | medium |
| orchestrator | run-budget stop | low | low | low-medium | human-gate | session / — | standard / low | | | high |
| orchestrator | worktree-isolation landing | low→medium | low | medium-high | mechanical + human-gate | session / — | standard / medium | | | medium-high |
| orchestrator | resume / orphan settlement | medium | medium | medium | mechanical (land proofs) + human | session / — | standard / medium | | | high |
| developer | fresh implement, round 1 | medium | high | high | mechanical (dense) + auditor + the yes | sonnet / — | **standard / medium** | economy / medium (= today) | standard / high (frontier / high for bugfix·hotfix·auth·persistence·migration) | medium |
| developer | fix rounds 2–3 (failure digest) | high | high | high | mechanical (land proofs) + advisory watch | sonnet (rides brief) / — | **standard / high** | brief's model / high (= today) | | high (scores) · medium (implementable) |
| developer | round 4 (model step) | high | high | high | mechanical + fix-cap adjudication | brief model + `Model:` line (prose) / — | **frontier / high** | | | high |
| developer | digest file write (in-spawn step) | low | high | low-medium | mechanical (schema, handshake, provenance) | rides spawn | rides spawn (alone: economy / low) | | | high |
| developer | blocked / typed-deviation report (in-spawn step) | medium | high | medium | mechanical (type) + human (ruling) | rides spawn | rides spawn (alone: standard / medium) | | | medium-high |
| auditor | implementation-diff review | high | medium-high | high | human-gate only (dod 8 MANUAL) | inherit / — | **standard / high** | standard / medium (effort only; never economy) | frontier / high (auth·persistence·migration) | high |
| auditor | converge mode | — | — | — | — | — | none exists | | | — |

## 4. JSON

```json
[
  {"skill": "spec-build", "unit": "orchestrator", "lens_or_step": "execute wave dispatch + re-brief round", "what_it_does": "preflight, emit, claim, spawn the wave (or inline under Mode: fast), validate digests, route typed deviations, land/release/fail, honour the round-4 Model: line", "current_model": "inherit (session)", "current_effort": "none (no brief)", "reasoning_depth": "medium", "format_precision": "medium", "context_volume": "medium-high", "exploration_breadth": "low-medium", "blast_radius": "medium", "downstream_verification": "mechanical (digests.py schema, mark.py transition refusals, land's scoped proofs, emit's evidence-missing)", "self_correction_available": "fix-rounds + confirm-stage", "spawns_per_run": "1 session x N waves (default budget 30 spawns/120 min)", "recommended_model_step": "standard", "recommended_effort": "medium", "rationale": "Fixed method with routing judgement (D-043 types, D-### rulings); every state transition is mechanically refused if wrong, so the step is the session's and effort stays medium.", "confidence": "high", "evidence": ["skills/spec-build/SKILL.md:157-158 — \"Spawn exactly the emitted payloads in ONE message — one developer each; deferred and chained tasks come up on a later emit.\"", "skills/spec-build/SKILL.md:162-164 — \"Collect digests. Validate each against its schema before reading anything from it (protocol/shared-protocol.md); a malformed digest goes back to the same developer.\"", "skills/spec-build/SKILL.md:166-171 — \"A TYPED deviation names its route: `scope:<paths>` → widen that task's `Touches:` under the D-### and re-emit it (no fix round — the work was never wrong); `spec-defect:<why>` → `mark.py release` and route to `/spec-design` (no fix round, no stronger model — a retry of a wrong task fails again); `other:` → the D-### ruling alone, as before.\"", "skills/spec-build/SKILL.md:186-189 — \"No per-task gate, no per-phase stop, no commit while implementing. **Rulings, not stalls**: a mid-execution conflict gets a D-### ruling (what, why, cost if wrong) and the wave keeps moving; stop and ask only for an irreversible or destructive operation\"", "skills/spec-build/SKILL.md:211-213 — \"`mark.py fail <spec> T### --evidence <file> --digest \"<line>\"` — mark.py refuses a digest that is not copied verbatim from the evidence file\"", "skills/spec-build/contracts/execution.md:27 — \"a hand-written `--resolution` holding an em dash or a line break is refused\"", "skills/spec-build/decisions/043-typed-deviations.md:5 — \"A wrong task could burn fix rounds 1–3 before the round-3 plan-suspicion doctrine caught it\"", "skills/spec-build/scripts/graph.py:1975 — \"— fix round 4: runs one model step above the developer brief's model\""]},
  {"skill": "spec-build", "unit": "orchestrator", "lens_or_step": "fix-cap adjudication and consequential-stop asks", "what_it_does": "at (fix 5/5) or a ruling-waiting gate, compose the D-050 five-part ask; recommendation only when D-044's same-signature evidence picks one; wait", "current_model": "inherit (session)", "current_effort": "none (no brief)", "reasoning_depth": "medium", "format_precision": "medium-high", "context_volume": "medium", "exploration_breadth": "low-medium", "blast_radius": "medium-high", "downstream_verification": "human-gate", "self_correction_available": "none beyond the gate (engine never re-spawns at cap)", "spawns_per_run": "<=1 per task at cap; rare", "recommended_model_step": "standard", "recommended_effort": "medium", "rationale": "A structured ask in a fixed format whose judgement is the owner's; the recommendation rule is keyed to evidence. No mechanical backstop for a badly framed ask, so effort stays medium; the human gate keeps the step at standard.", "confidence": "high", "evidence": ["skills/spec-build/contracts/delivery-pass.md:172-174 — \"A consequential stop is one whose next move is the owner's judgment, not an edit: a task at the fix cap, a review that hands a decision over, a ruling a gate waits on.\"", "skills/spec-build/contracts/delivery-pass.md:185-187 — \"Recommendation: only when a rule or the evidence picks one option. Name it and the reason. Otherwise the line reads `No recommendation: <why this is the owner's call>`.\"", "skills/spec-build/contracts/delivery-pass.md:197 — \"An unanswered ask is not an answer: stop and wait\"", "skills/spec-build/contracts/execution.md:71-75 — \"**Same-signature (D-044)**: each round's evidence names its failing command; when the SAME command fails 3 consecutive rounds, `mark.py fail` says so ... a repeated signature means another round, or a stronger model, re-runs the same failing command.\""]},
  {"skill": "spec-build", "unit": "orchestrator", "lens_or_step": "the delivery pass (proofs, regression, scope, clean, verifiers, mutate, dod, auditor dispatch, delivery block, summary)", "what_it_does": "delivery-pass.md steps 1-4: run every instrument, spawn the auditor, trace reds to tasks, draft the delivery block, resolve BLOCKs, own or rule WARN/NIT, present the summary for the yes", "current_model": "inherit (session)", "current_effort": "none (no brief)", "reasoning_depth": "high", "format_precision": "high", "context_volume": "high", "exploration_breadth": "medium", "blast_radius": "high", "downstream_verification": "both (dod 15 gates mechanical + the user's yes, gate 10 SIGN-OFF)", "self_correction_available": "confirm-stage (the yes); a fix round re-runs the ENTIRE pass", "spawns_per_run": "1 auditor (+1 per re-run after a fix round)", "recommended_model_step": "standard", "recommended_effort": "high", "rationale": "Cross-document synthesis and root-cause diagnosis = high effort (heuristic 5). Reasoning high and blast high but downstream is mechanical AND a human gate, so the step stays standard (heuristic 1). The orchestrator's heaviest step.", "confidence": "high", "evidence": ["skills/spec-build/contracts/delivery-pass.md:13-16 — \"**Proofs** — `scripts/audit.py proofs <spec-dir> --run`: every TC pass condition green, fresh in this session ... MANUAL TCs stay yours; a flaky rerun is a finding — a waived flake is a lying green.\"", "skills/spec-build/contracts/delivery-pass.md:80 — \"Resolve every BLOCK; own or rule every WARN/NIT.\"", "skills/spec-build/contracts/delivery-pass.md:85-89 — \"**Delivery summary → the user's yes** — present the proof and regression results, the `deps:` lines (a new dependency is never silent), the review findings with each resolution or ruling, what will be parked, every D-###, every irreversible change, the docs impact, and the files changed. Tick and commit only on the user's explicit yes to this summary\"", "skills/spec-build/contracts/delivery-pass.md:159 — \"- `- Proof: TC-### — <ruling>` — one per proof the environment cannot run\"", "skills/spec-build/scripts/audit.py:2270-2274 — \"(8, \"REVIEW\", \"MANUAL\", \"auditor BLOCKs = 0; WARN/NIT fixed or parked to specs/BACKLOG.md\"), (9, \"RULINGS\", \"MANUAL\", \"every D-### surfaced in the delivery summary\"), (10, \"SIGN-OFF\", \"MANUAL\", \"explicit yes on the summary\"),\"", "skills/spec-build/scripts/audit.py:164-165 — \"block  — drafts the delivery block the dod gates 1 and 11-14 read\"", "skills/spec-build/contracts/delivery-pass.md:230-232 — \"Anything fails → nothing ticked, nothing committed: localize with the scope diff, run the fix round, and re-run the ENTIRE pass from its proof step\""]},
  {"skill": "spec-build", "unit": "orchestrator", "lens_or_step": "tick, C1, C2, Status: done, retro, archive", "what_it_does": "tick.py with proof notes and parked lines; stage C1 by path; write Delivered:/Status: done/INDEX/retro; stage C2 by path (never spawns/); archive.sh on request", "current_model": "inherit (session)", "current_effort": "none (no brief)", "reasoning_depth": "low-medium", "format_precision": "high", "context_volume": "medium", "exploration_breadth": "low", "blast_radius": "high (local commits; push is /spec-ship)", "downstream_verification": "both (tick.py validation, check.py on the delivered docset, archive.sh refusal, audit.py archived + the yes)", "self_correction_available": "human-gate (yes before tick/commit)", "spawns_per_run": "1", "recommended_model_step": "standard", "recommended_effort": "medium", "rationale": "Heuristic 4: a commit is a semi-irreversible record, at least standard + medium; the human gate lowers but never removes it. tick.py is mechanical; by-path staging and the spawns/ exclusion are prose only.", "confidence": "high", "evidence": ["skills/spec-build/contracts/delivery-pass.md:98-100 — \"**C1 — the implementation commit**: code + tests + ticked task.md together, its message scoped `(<spec-name>)` — scope attributes commits by it. Stage by path, never `git add -A` or `git add .`\"", "skills/spec-build/contracts/delivery-pass.md:114 — \"Never `spawns/`: emitted payloads and the auditor's diff patch, regenerable and not a record.\"", "skills/spec-build/scripts/tick.py:9-11 — \"The full prospective text — ticks, done-lines, and burndown — is computed and validated before any write.\"", "skills/spec-build/observations/rule-ledger.md:22 — \"| Commits are staged by path; `spawns/` is never staged | contracts/delivery-pass.md steps 7–8 | prose |\"", "skills/spec-build/observations/rule-ledger.md:18 — \"| Tick and commit only on the user's yes to the delivery summary | contracts/delivery-pass.md step 5 | prose |\""]},
  {"skill": "spec-build", "unit": "orchestrator", "lens_or_step": "converge (re-ground is spec-design's; audit.py converge; appended tasks)", "what_it_does": "after a re-ground, list NEW GAP / REGRESSED Code-state items and turn each into a task entry with the next free T-ID", "current_model": "inherit (session)", "current_effort": "none (no brief)", "reasoning_depth": "medium", "format_precision": "high", "context_volume": "medium", "exploration_breadth": "medium", "blast_radius": "medium", "downstream_verification": "mechanical (check.py)", "self_correction_available": "fix-rounds / check.py", "spawns_per_run": "0-1 (no agent spawn; not part of the pass)", "recommended_model_step": "standard", "recommended_effort": "medium", "rationale": "Heuristic 2: parser-exact task entries (D-012's task-breaker rule) => at least standard. Rare; never spawned; bounded by check.py.", "confidence": "medium", "evidence": ["skills/spec-build/scripts/audit.py:132-135 — \"converge — diffs specs/<name>/tech-spec.md § Code state against its last committed version ... run this AFTER re-grounding in place (`graph.py --emit-spawns --repair tech`), never before.\"", "skills/spec-build/scripts/audit.py:142-143 — \"the orchestrator turns each into a task (next free T-ID via `check.py --next-ids`) instead of the drift going unnoticed.\"", "skills/spec-build/scripts/graph.py:1546-1547 — \"`--repair {node}`: this package ({SKILL_NAME}) does not ship {missing} — run the repair from {owner}`\"", "skills/spec-build/decisions/026-no-audit-gates.md:33 — \"keeps scope/clean/proofs/dod/converge/archived and loses `pre-execute` and `evidence`\"", "skills/spec-design/decisions/016-round-one-cheap-tier.md:27 — \"checks already police mechanically: a drifted T-ID or burndown row fails `check.py` before anything downstream reads task.md\""]},
  {"skill": "spec-build", "unit": "orchestrator", "lens_or_step": "run-budget stop", "what_it_does": "relay the engine's AWAITING HUMAN: run budget line with its two ways on; re-enter with --budget-* or 0 only on the owner's word", "current_model": "inherit (session)", "current_effort": "none (no brief)", "reasoning_depth": "low", "format_precision": "low", "context_volume": "low", "exploration_breadth": "none", "blast_radius": "low-medium", "downstream_verification": "human-gate", "self_correction_available": "none needed", "spawns_per_run": "<=1", "recommended_model_step": "standard", "recommended_effort": "low", "rationale": "The engine composes the stop; the session relays and waits. Nothing is diagnosed; the human gate is the whole check.", "confidence": "high", "evidence": ["skills/spec-build/decisions/059-run-budgets.md:25-28 — \"**The refusal is the run's own line.** `AWAITING HUMAN: run budget — <what> used <n> of <n>`, with why it matters and the two ways on ... the first line `graph.py --run` parks on, built by the same function\"", "skills/spec-build/decisions/059-run-budgets.md:23 — \"Tokens are not a budget: no harness reports them to the kit.\""]},
  {"skill": "spec-build", "unit": "orchestrator", "lens_or_step": "worktree-isolation landing (--isolate worktree)", "what_it_does": "mark.py land proves the worktree, checks the main tree against the cut, applies the delta to the working tree; on refusal settle by hand and land again, or release (discards the work)", "current_model": "inherit (session)", "current_effort": "none (no brief)", "reasoning_depth": "low (happy path) to medium (refusal path)", "format_precision": "low", "context_volume": "medium", "exploration_breadth": "low-medium", "blast_radius": "medium-high (release destroys work; hand-settled merge can lose edits)", "downstream_verification": "mechanical (D-058 s5, D-070 refusals, landed/<spec>.json) + human-gate for the destructive move", "self_correction_available": "fix-rounds (land again)", "spawns_per_run": "per isolated task (opt-in)", "recommended_model_step": "standard", "recommended_effort": "medium", "rationale": "Heuristic 4: a destructive option is on the table; the refusals do the checking, so the step stays the session's; medium rather than low because the refusal path is a hand merge over uncommitted work.", "confidence": "medium-high", "evidence": ["skills/spec-build/SKILL.md:114-120 — \"It refuses while the main tree holds an uncommitted change made there since the cut that this spec's landings did not merge — work its proofs never ran on. ... the task stays claimed and its worktree stays until you settle the tree by hand and land again, or `release` — which discards the worktree with the work.\"", "skills/spec-build/decisions/070-land-refuses-a-main-tree-its-proofs-never-ran-on.md:11 — \"**With a worktree present, `land` refuses before the proofs while the main tree holds an uncommitted change its proofs never saw — exit 1, nothing written, the task stays claimed, the worktree stays.**\"", "skills/spec-build/decisions/058-opt-in-worktree-per-task.md:47 — \"**A delta the main tree will not take clean is refused — exit 1, nothing written.**\"", "skills/spec-build/SKILL.md:188-191 — \"stop and ask only for an irreversible or destructive operation\""]},
  {"skill": "spec-build", "unit": "orchestrator", "lens_or_step": "resume / orphan settlement", "what_it_does": "per claimed task: read the digest column, land/release/re-emit; no digest: read git diff of the Touches files, re-run acceptance commands, land --digest or release --reason orphan; never reset the tree", "current_model": "inherit (session)", "current_effort": "none (no brief)", "reasoning_depth": "medium", "format_precision": "medium", "context_volume": "medium", "exploration_breadth": "medium", "blast_radius": "medium", "downstream_verification": "mechanical (land's proofs) + human (orphans are a consequential stop)", "self_correction_available": "fix-rounds", "spawns_per_run": "<=1 per interrupted run", "recommended_model_step": "standard", "recommended_effort": "medium", "rationale": "A judgement over a diff inside a scripted path, mechanically backed by land's proofs.", "confidence": "high", "evidence": ["skills/spec-build/SKILL.md:40-41 — \"**Resume** — a session killed mid-execute: the same invocation, then `contracts/execution.md` § Resume — the markers in task.md are the whole state.\"", "skills/spec-build/contracts/execution.md:100-102 — \"1. Read `git status` and `git diff -- <the task's Touches files>` to see what the dead developer left. 2. Re-run the task's acceptance commands. Green, and the diff is the task → `mark.py land <spec> T### --digest \"<the developer's digest line>\"`.\"", "skills/spec-build/contracts/execution.md:106-107 — \"its partial edits stay in the tree for that developer to continue — never reset the tree to clean up.\"", "skills/spec-build/contracts/delivery-pass.md:203-204 — \"an orphaned claim the owner must settle (the resume path's orphan flags — land, release or drop judged from the diff)\""]},
  {"skill": "spec-build", "unit": "developer", "lens_or_step": "fresh implement of one task (round 1)", "what_it_does": "implement exactly one T### inside its Touches: read task/FR/tech-spec area/Code state, regression test first for bugfix/hotfix, smallest change, reuse before writing, breaking changes with every caller, run acceptance commands, return digest + commit-line, write digest file last", "current_model": "sonnet", "current_effort": "none", "reasoning_depth": "medium", "format_precision": "high", "context_volume": "medium", "exploration_breadth": "medium", "blast_radius": "high", "downstream_verification": "mechanical (dense): digests.py schema, tools handshake, ledger-vouched provenance, scoped proofs at mark.py land, delivery-pass proofs/regression/scope/clean/verifiers/dod, then auditor + the user's yes", "self_correction_available": "fix-rounds (4) + self-check reruns (2) + confirm-stage", "spawns_per_run": "N (one per task; the multiplier; default budget 30/run)", "recommended_model_step": "standard (cost-first: economy = today's sonnet)", "recommended_effort": "medium", "rationale": "Heuristic 1 (medium reasoning) and heuristic 2 (format_precision high, never economy) both give standard; heuristic 3's one-step-cheaper permission is real because the gates are dense, immediate and cheap to retry, but it should be spent on evidence: D-016 priced the cheap tier on a two-rung step-up D-051 halved, the format load grew since (D-040/043/054/061), and no eval or ledger reader records a round-1 pass rate by model.", "confidence": "medium", "evidence": ["skills/spec-build/agents/developer.md:10 — \"model: sonnet\"", "skills/spec-build/agents/developer.md:107-109 — \"4. **Reuse before writing**: grep the task's area for an existing utility/helper before adding a new one — reuse only on a clean fit; a near-match bent to fit is worse than a small duplicate.\"", "skills/spec-build/agents/developer.md:117-118 — \"5. **Breaking changes**: an in-repo-only interface changes atomically — every caller updated in this task\"", "skills/spec-build/agents/developer.md:159 — \"`digest: task <T###> · status <implemented|already-satisfied|blocked:why> · files <n> · commit-line <suggested line> · deviation <none | scope:<paths> | spec-defect:<why> | other:<summary needing D-###>> · note <none | acceptance command red outside my files: command — file>`\"", "skills/spec-build/scripts/digests.py:178-179 — \"REQUIRED_TOOLS = { \"developer\": ((\"Write\", \"Edit\"), (\"Bash\",)),\"", "skills/spec-build/decisions/054-strict-digest-schemas.md:24 — \"every key present, in order, no unknown key, every value of its kind\"", "skills/spec-build/decisions/054-strict-digest-schemas.md:47-48 — \"to the same agent and the spawn re-runs; it burns no fix round and changes no status.\"", "skills/spec-build/scripts/mark.py:659-660 — \"refused: no auto proof ran for {task_id} — land needs at least one runnable acceptance command green\"", "skills/spec-build/contracts/execution.md:26 — \"| `(in-progress)` | digest `implemented` or `already-satisfied`, and `audit.py proofs <spec> --run --task T###` is green | `mark.py land <spec> T###` — an `unverified` digest (no `wave` or `claim` row records it, nothing vouches it) is refused like a malformed one\"", "skills/spec-build/observations/rule-ledger.md:19-20 — \"| The developer touches nothing under `specs/` beyond its own task note | agents/developer.md | prose — the brief says frontmatter cannot scope paths |\" / \"| The developer never commits and never moves the tree | agents/developer.md | prose |\"", "skills/spec-design/decisions/016-round-one-cheap-tier.md:11-12 — \"**Decision**: `agents/spec-task-breaker.md` and `agents/spec-implementer.md` change `model: inherit` -> `model: sonnet`.\"", "skills/spec-design/decisions/016-round-one-cheap-tier.md:20-22 — \"they are the volume roles. A spec spawns the authoring wave once, but execute spawns one implementer per task and re-briefs up to five rounds per task — the implementer is the multiplier the 15×-a-solo-pass estimate is mostly made of.\"", "skills/spec-design/decisions/016-round-one-cheap-tier.md:39-40 — \"A cheap-tier implementer that passes round 1 (the common case — tasks are commit-sized by construction) costs the cheap rate\"", "skills/spec-design/decisions/016-round-one-cheap-tier.md:51-53 — \"Both roles' outputs remain behind the same mechanical gates they were behind at the flagship tier; the tier changes the odds on already-guarded failure modes, not the modes.\"", "skills/spec-build/observations/open-items.md:14-16 — \"**Scratch-only eval corpus** — accepted limitation: the recorded results for e4–e6 ... all ran in scratch repos; no real-repo execution run is recorded yet.\""]},
  {"skill": "spec-build", "unit": "developer", "lens_or_step": "fix rounds 2-3 (re-brief with the failure digest)", "what_it_does": "same brief plus the round's evidence embedded verbatim (<=200-line note tail), round history, the Rounds line and from round 2 the same-signature rule; diagnose why the acceptance command is red, fix, re-run; may append to the note", "current_model": "sonnet (rides the brief: rounds 1-3 run on the brief's model)", "current_effort": "none", "reasoning_depth": "high", "format_precision": "high", "context_volume": "medium-high", "exploration_breadth": "medium-high", "blast_radius": "high", "downstream_verification": "mechanical (land re-runs the proofs) + advisory same-signature watch", "self_correction_available": "fix-rounds (remaining) + self-check", "spawns_per_run": "<=2 per failed task", "recommended_model_step": "standard", "recommended_effort": "high", "rationale": "Root-cause diagnosis = high effort (heuristic 5); reasoning high but downstream mechanical, so standard not frontier (heuristic 1). Today the ladder's weak link: a task that failed once at the cheap tier is diagnosed twice more at the cheap tier because the engine gives rounds 1-3 one model.", "confidence": "high (scores); medium (implementable without an engine change)", "evidence": ["skills/spec-build/SKILL.md:228-229 — \"Four rounds spawn, the fifth failure stops. Rounds 1–3 run on the brief's model.\"", "skills/spec-build/SKILL.md:222-224 — \"Re-emit, `mark.py claim` the fresh wave, and spawn. Continue the same developer if the harness can message a finished agent; otherwise a fresh spawn — the payload carries the note and the evidence either way.\"", "skills/spec-build/scripts/graph.py:362 — \"FIX_NOTE_LINE_CAP = 200\"", "skills/spec-build/agents/developer.md:80-86 — \"5. On a fix round: the failure evidence that opened it and any prior attempts, embedded verbatim from `specs/<name>/notes/T###.md`. ... either way the embedded evidence is the whole story — never rely on memory of an earlier attempt.\"", "skills/spec-build/decisions/044-same-failure-signature.md:36-37 — \"The tier-up round (round 4) is spared for failures that actually vary, which is the only kind a stronger model can hold.\""]},
  {"skill": "spec-build", "unit": "developer", "lens_or_step": "round 4 (the model step)", "what_it_does": "the fourth fix round on a fresh developer one model step up; the payload header carries the Model: line and, under --native-agents, keeps the brief", "current_model": "brief model + a Model: line that is prose to the orchestrator", "current_effort": "none", "reasoning_depth": "high", "format_precision": "high", "context_volume": "high", "exploration_breadth": "high", "blast_radius": "high (the last attempt before the cap)", "downstream_verification": "mechanical (land's proofs) + human (fix-cap adjudication)", "self_correction_available": "none left (the last round that spawns)", "spawns_per_run": "<=1 per task; rare", "recommended_model_step": "frontier (<model>+1)", "recommended_effort": "high", "rationale": "The one unit where frontier is met by design: three failures at the brief's model, no self-correction left, a human adjudication behind it. Nothing verifies the step happened.", "confidence": "high", "evidence": ["skills/spec-build/SKILL.md:234-237 — \"Round 3 failing suspects the plan: repair the area's tech/tasks docs through `/spec-design` before round 4 — the last round that spawns — which goes to a fresh developer one model step up; its payload's `Model:` line says so.\"", "skills/spec-build/scripts/graph.py:306-311 — \"MODEL_STEP_ROUND = 4\" / \"- Model: this round runs one model step above the developer brief's model — fix round 4, the last round that spawns, after rounds 1–3 came back wrong at that model: four rounds spawn, the fifth failure stops\"", "skills/spec-build/scripts/graph.py:1578-1580 — \"MODEL_STEP_SUFFIX = \"+1\"\" / \"return model + MODEL_STEP_SUFFIX if model_step(item) else model\"", "skills/spec-build/decisions/051-fix-cap-is-four-attempts-and-a-stop-marker.md:60-62 — \"The `Model:` line is prose to the orchestrator: nothing mechanical verifies which model answered\"", "skills/spec-build/decisions/052-model-step-replaces-the-model-tier.md:19-21 — \"**A model's strength is a `model step`.** ... The kit names no model id; each harness dialect maps the brief's model its own way.\"", "skills/spec-build/SKILL.md:242-244 — \"Where the harness offers no stronger model — or `Mode: fast` has you implementing inline — say so in your run output instead of silently taking the round on the same model.\"", "HARNESS-FACTS.md:78 — \"No runner on any harness resolves `<model>+1`\""]},
  {"skill": "spec-build", "unit": "developer", "lens_or_step": "final-action digest file write (in-spawn step)", "what_it_does": "write the digest verbatim to specs/<name>/digests/wave-<N>/implementer-T###.md as the final action; tools: report as the literal first line; in the main tree's spec dir even under worktree isolation", "current_model": "rides the spawn (sonnet)", "current_effort": "none", "reasoning_depth": "low", "format_precision": "high", "context_volume": "low", "exploration_breadth": "none", "blast_radius": "low-medium (a wrong or misplaced file = re-spawn)", "downstream_verification": "mechanical (schema, tools handshake, provenance sweep, land refusals)", "self_correction_available": "re-spawn (no fix round)", "spawns_per_run": "part of every developer spawn", "recommended_model_step": "n/a (inseparable; rides the spawn's step) - alone, economy would suffice", "recommended_effort": "low (alone); rides the spawn", "rationale": "Pure transcription with a mechanical refusal on every slip; the refusal costs a re-spawn, not a round. Listed because it is the step where a cheap model most plausibly slips.", "confidence": "high", "evidence": ["skills/spec-build/agents/developer.md:162-164 — \"write the digest there verbatim as your FINAL action (spec-build D-040)\"", "skills/spec-build/scripts/graph.py:346-349 — \"The first line of your reply — and, when your payload names a digest file, of that file, above the `digest:` line — is `tools: <the tools you actually hold, comma-separated>`.\"", "skills/spec-build/protocol/shared-protocol.md:22-25 — \"Your reply opens with one line, and so does your digest file, above its `digest:` line: `tools: <the tools you actually hold, comma-separated>`. It is the literal first line, with nothing before it\"", "skills/spec-build/decisions/061-a-forged-tools-report-is-a-malformed-digest.md:24-25 — \"**A report that is not the file's first line is no report.** The file then fails the handshake like one that carries none\"", "skills/spec-build/decisions/064-an-isolated-digest-is-read-from-the-main-tree.md:11-12 — \"**`land` reads the digest where the payload says to write it** — `<spec_dir>/digests/wave-<N>/implementer-T###.md` under the main tree\""]},
  {"skill": "spec-build", "unit": "developer", "lens_or_step": "blocked / typed-deviation reporting (in-spawn step)", "what_it_does": "classify blocked:why vs deviation scope:/spec-defect:/other:; undo own edits by path; a red command in a wave-mate's file goes in note, not fixed", "current_model": "rides the spawn (sonnet)", "current_effort": "none", "reasoning_depth": "medium", "format_precision": "high", "context_volume": "low-medium", "exploration_breadth": "low", "blast_radius": "medium (a wrong type is a wrong route)", "downstream_verification": "mechanical for the type (schema + land's routing); human for the D-### ruling; none for undo-by-path", "self_correction_available": "re-spawn / ruling", "spawns_per_run": "<=1 per task, when it happens", "recommended_model_step": "n/a (inseparable; rides the spawn's step) - alone, standard", "recommended_effort": "medium (alone); rides the spawn", "rationale": "D-043's point is that the type routes the task; a spec-defect mis-typed as other: burns the ladder D-043 built to spare. The undo-by-path half is prose only. Second reason (after rounds 2-3) the developer brief wants a standard step.", "confidence": "medium-high", "evidence": ["skills/spec-build/agents/developer.md:53-55 — \"Genuinely blocked (missing dependency, contradicts Code state evidence) → undo your own edits and report `blocked:why` — do not leave half-done work behind.\"", "skills/spec-build/agents/developer.md:62-64 — \"An acceptance command that fails only because of a file outside your `Touches:` set is not yours to fix — the file belongs to a wave-mate or to another task.\"", "skills/spec-build/scripts/digests.py:69-74 — \"DEVIATION = _kind(\"`none`, `scope:<paths>`, `spec-defect:<why>` or `other:<summary>`\", r\"none|(?P<kind>scope|spec-defect|other):\\s*\\S.*\")\"", "skills/spec-build/decisions/043-typed-deviations.md:33-34 — \"`spec-defect:` → `mark.py release` and route to `/spec-design` — no fix round, no higher tier; a stronger model re-implements a wrong task just as wrongly\"", "skills/spec-build/scripts/mark.py:622-624 — \"a blocked digest is not a landing: `mark.py release` the task and {route}\""]},
  {"skill": "spec-build", "unit": "auditor", "lens_or_step": "implementation-diff review (delivery pass)", "what_it_does": "read reviewer-diff.patch (complete final diff + untracked files) against task/tech-spec/test/CONSTITUTION for seven checks; numbered BLOCK/WARN/NIT findings with verbatim quotes; digest line whose counts match", "current_model": "inherit", "current_effort": "none", "reasoning_depth": "high", "format_precision": "medium-high", "context_volume": "high", "exploration_breadth": "medium", "blast_radius": "high", "downstream_verification": "human-gate only (dod gate 8 REVIEW is MANUAL; optional /spec-review branch)", "self_correction_available": "confirm-stage (the yes; a fix round on BLOCK)", "spawns_per_run": "1 per pass (+1 per re-run)", "recommended_model_step": "standard (quality-first: frontier for auth/persistence/migration)", "recommended_effort": "high", "rationale": "Heuristic 1's frontier condition is met (high reasoning, high blast, no mechanical downstream) but heuristic 3 places the cheap side on the developer and the confirm-stage here; D-016 locked this role at inherit because nothing re-checks the checker. Effort high = adversarial review / threat modelling (check 2). Model right today; effort unsaid.", "confidence": "high", "evidence": ["skills/spec-build/agents/auditor.md:13 — \"model: inherit\"", "skills/spec-build/agents/auditor.md:4-10 — \"Adversarial review agent in two modes. ... implementation-diff mode (spec-build, before tick/delivery) reads the final diff against the recorded contract. Reports what check.py structurally cannot see ... Writes NOTHING: the findings list is the entire deliverable.\"", "skills/spec-build/agents/auditor.md:49-53 — \"the base SHA and the path of `reviewer-diff.patch`, the complete final diff written beside your payload — you hold no shell and run no git. Its header lists the untracked files the diff omits: Read each in full\"", "skills/spec-build/agents/auditor.md:100-106 — \"2. **Unsafe change** — injection, unsafe deserialization, missing authorization/authentication check, secret exposure ... 3. **Test deception** — tests that mock the asserted behavior, pin current defects, ignore failure paths\"", "skills/spec-build/agents/auditor.md:122-124 — \"Output format — numbered findings, each exactly: `BLOCK | WARN | NIT · <file> · \"<verbatim quote>\" · <suggested fix>`\"", "skills/spec-build/agents/auditor.md:135 — \"Unsure between BLOCK and WARN? Choose WARN and say why\"", "skills/spec-build/scripts/audit.py:2270 — \"(8, \"REVIEW\", \"MANUAL\",\"", "skills/spec-design/decisions/016-round-one-cheap-tier.md:15-17 — \"`spec-reviewer` stays locked at `inherit` — adversarial judgment is the one role with no mechanical backstop (its findings are the deliverable; nothing re-checks the checker)\"", "skills/spec-build/contracts/delivery-pass.md:71-74 — \"The auditor is one reader: for a change touching auth, persistence, or a migration — or whenever the user asks — also run `/spec-review branch` and treat its confirmed findings like the auditor's.\"", "tools/tests/test_omp_defs.py:97-102 — \"test_tiered_set_matches_decisions_012_and_016 ... self.assertEqual(tiered, {\"spec-analyst\", \"spec-developer\"})\""]},
  {"skill": "spec-build", "unit": "auditor", "lens_or_step": "converge mode", "what_it_does": "none exists: the auditor has two modes (contract, implementation-diff); audit.py converge is a script mode following spec-design's --repair tech, which this package refuses", "current_model": "n/a", "current_effort": "n/a", "reasoning_depth": "n/a", "format_precision": "n/a", "context_volume": "n/a", "exploration_breadth": "n/a", "blast_radius": "n/a", "downstream_verification": "n/a", "self_correction_available": "n/a", "spawns_per_run": "0", "recommended_model_step": "n/a (no spawn)", "recommended_effort": "n/a", "rationale": "No auditor spawn is involved in converge; the orchestrator converge unit covers it.", "confidence": "high", "evidence": ["skills/spec-build/agents/auditor.md:4 — \"Adversarial review agent in two modes.\"", "skills/spec-build/agents/auditor.md:87 — \"**Implementation-diff mode** — read `reviewer-diff.patch`\"", "skills/spec-build/scripts/graph.py:1546-1547 — \"`--repair {node}`: this package ({SKILL_NAME}) does not ship {missing} — run the repair from {owner}`\""]}
]
```

## 5. Pinning surface for this skill

**The line itself and its generated views**
- `skills/spec-build/agents/developer.md:10` — `model: sonnet` (the source). `skills/spec-build/agents/auditor.md:13` — `model: inherit`.
- root `agents/developer.md`, `agents/auditor.md` — generated byte-verbatim views via `tools/agent-defs.py` (AGENTS.md: "root `agents/` personas ← `skills/*/agents/*.md`"); regenerate-only. Any `effort:` line added to a brief appears here verbatim.
- `tools/omp-defs.py` (generated omp defs): any explicit model → `model: "@smol"`; `inherit` → no model line; `effort: low` → `thinking-level: low`, any other `effort:` value dropped (`tools/omp-defs.py:37` — "`effort: low` -> `thinking-level: low`; absent -> omitted."; `:136-137`). So `effort: medium|high` reaches no harness today.

**Tests that fail when a model/effort line on this skill's briefs changes**
- `tools/tests/test_omp_defs.py:97-102` — `ModelTierTests::test_tiered_set_matches_decisions_012_and_016` pins the tiered set to exactly `{"spec-analyst", "spec-developer"}`: moving the developer to `inherit` fails it; tiering the auditor fails it.
- `tools/tests/test_omp_defs.py:117-125` — `::test_thinking_level_unaffected_by_model_tier` asserts the developer has a model line and that no archetype carries `thinking-level:` — any `effort: low` on developer or auditor fails it. `:112-115` `::test_non_tiered_roles_have_no_model_line` — the auditor must keep no explicit model.
- `skills/spec-build/tests/test_execute_gates.py:1175` — `["sonnet+1"]` (the `{model}` token on round 4) and `:1186` — `["sonnet", "sonnet"]` (every other round): both derive from the brief's frontmatter via `graph.brief_model`, so they change with the line. `:1333`, `:1396`, `:1405`, `:1419` — the ledger `wave` row's `model` field and the provenance line `model sonnet · harness zcode`. `Gate006WaveAndFixRoundTests::test_an_open_fix_round_reopens_a_landed_task_with_its_evidence` (`:782`) pins the `Model:` line text in both payload forms.
- `skills/spec-build/tests/test_mark.py:1004,1066`; `test_run_budgets.py:359`; `test_claim_registry.py:502`; `skills/spec-design/tests/test_digests.py:382` — provenance/ledger fixtures carrying `model="sonnet"`.
- `tools/tests/test_kit_rules.py:118` — `BudgetsTruthTests::test_developers_fix_cap_matches_the_engine` derives the stated count from `graph.FIX_CAP`; `KitRulesParityTests` (`:73`) pins that only `developer.md` and `spec-review-fixer.md` carry the generated `§ Engineering rules` / `§ Budgets`. The Budgets text itself says "Rounds 1–3 run on your brief's model; round 4 goes to a fresh developer one model step up" (`skills/spec-build/agents/developer.md:252-256`, source `rules/agent-limits.md`) — a change to which round steps up is an edit there plus a regenerate.
- `tools/tests/test_parity.py:58` — `ArchetypeParityTests::test_shared_briefs_identical_across_the_trio` pins `auditor.md` and `protocol/shared-protocol.md` byte-identical across spec-define/spec-design/spec-build: an `effort:` on the auditor must land in all three copies (edit the master, replicate). `ParityTests` pins the `graph.py`/`specstate.py`/`digests.py` closure; `DigestSchemaParityTests` pins `digests.py`.
- `tools/tests/test_agent_defs.py:192` — `DroidDefsTests::test_names_valid_and_model_inherits` (Droid forces `model: inherit`); `:239` — `KiloDefsTests::test_model_omitted_and_body_verbatim`. Neither harness sees a model or effort change on the brief.

**Rules carriers, rubrics, ADRs**
- `rubrics/kit-grading-rubric.md:122-126` (A3) — "`sonnet` is exempt: the family-level tier alias omp-defs translates to `@smol` (D-012), not a portability defect"; any other provider-specific name is a defect. `rubrics/skills-and-agents-review-rubric.md:136` (G6) says the same.
- `GLOSSARY.md:46` — "model step" is a defined term: "a step relative to the brief's own model, never a model id, for the runner to resolve."
- ADRs that would need a new entry (C-05, append-only) rather than a silent edit: spec-design **D-012** (the tiering port; locked implementer/reviewer at inherit), spec-design **D-016** (the cheap-tier decision for task-breaker + implementer), spec-build **D-051** (four rounds; round-4 `Model:` line; "No stronger model is a said thing"), **D-052** (`model step` vocabulary), **D-055** (the ledger records the brief's `model:`), spec-design **D-068** (the `Model:` line), **D-044** / **D-066** (same-signature), spec-design **D-015**/**D-017** (Droid: "Task `complexity` mirrors the briefs' `model:` frontmatter (the D-016 cheap tier maps to `light`)" — D-017:21-23).
- `HARNESS-FACTS.md:34` (omp mapping fact), `:63` (`@smol` resolves to an install-chosen model — an assumption), `:70-78` (open assumptions: whether a spawn can override the registered `spec-developer` type's model, per harness; no runner resolves `<model>+1`), `:85` (the ledger records the request, never the model that answered).

**Harness-specific notes on models, effort and thinking**
- Claude Code: the brief installs as-is (`model: sonnet`); no `effort:` → the harness's default thinking; the round-4 spawn-time override is unverified (HARNESS-FACTS:70).
- omp: `sonnet` → `@smol`; `effort: low` → `thinking-level: low`; `<model>+1` becomes `@smol+1`-shaped, which no runner resolves (HARNESS-FACTS:75, :78).
- Factory Droid: defs force `model: inherit`; the step rides the Task call's `complexity` (light/medium/heavy); D-017 maps the D-016 cheap tier to `light`. An `effort:` line is inert here.
- Kilo: no model line; opencode: omits `model`; zcode: no registered agents (fallback spawn); Codex/Gemini: no def dialect installed — round 4 has route (ii) alone (HARNESS-FACTS:71-73).
- `Mode: fast` (tiny tier): there is no spawn to step up — SKILL.md:242-244 orders the session to say so.

**Why the developer is on the cheap tier — the recorded decision and its evidence**
- The decision is **spec-design D-016** (`skills/spec-design/decisions/016-round-one-cheap-tier.md`), taken in the monolith era for `spec-implementer`; spec-build inherited the line when the package split. D-012 had named implementer and reviewer as "the two that must not run cheaper without the same kind of explicit, reviewed decision this ADR is making for the other two" (012:28-31); D-016 is that decision for the implementer, and it kept the reviewer at `inherit` ("adversarial judgment is the one role with no mechanical backstop", 016:15-17).
- **What it assumed**: (1) volume — "execute spawns one implementer per task and re-briefs up to five rounds per task — the implementer is the multiplier the 15×-a-solo-pass estimate is mostly made of" (016:20-22); (2) "tasks are commit-sized by construction" so round 1 "the common case" passes at the cheap rate (016:39-40); (3) a **two-rung** escalation — "rounds 4–5 go to a fresh implementer one tier up" (016:35) — which spec-build D-051 later cut to one round ("Four attempts; `(fix 5/5)` is the stop marker", 051:24), so the cheap tier now gets three attempts and the step-up one, not two; (4) "Both roles' outputs remain behind the same mechanical gates they were behind at the flagship tier; the tier changes the odds on already-guarded failure modes, not the modes" (016:51-53); (5) visibility — "the rounds are annotated in task.md (`(fix n/5)`), so the regression is visible per task and adjudicable" (016:45-48).
- **Evidence it cited**: none measured. Its numbers are an estimate ("the 15×-a-solo-pass estimate") and the cap; its safety argument is the existence of gates. Since then the format load on the same brief grew (digest file D-040, typed deviations D-043, strict schema D-054, tools-first-line D-061), and no eval result records which model ran a developer (`evals/results/*.md` carry verdicts only; `observations/open-items.md:14-17` — "Scratch-only eval corpus ... no real-repo execution run is recorded yet"). The ledger now records the requested model per digest (D-055) but "no command answers 'which model took fewer fix rounds as the developer'" (`plans/intents/model-scorecard/intent.md:27-29` — "So a brief's `model:` line is set by taste").
- **What is NOT gated mechanically around the developer** (`observations/rule-ledger.md:19-22`, "Held by machinery: 7 of 12"): no `specs/` writes beyond its note, no commits, no tree-moving, by-path staging, tick-on-yes — all prose. What IS gated: the span gate, wave file-disjointness, the fix cap, tick refusal on an open round, the tick-commit park, archive-on-delivery, and the auditor's read-only tool list.
