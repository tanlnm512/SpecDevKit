# spec-ship — task inventory and model/effort evidence

## 1. What the skill does and how it spawns

- Span: a delivered spec's commit (`Delivered: commit @ <sha>`, `Status: done`) → branch pushed → PR opened from the spec's own records → CI read → review threads answered → after the merge, the delivery record re-pointed. It never merges, force-pushes, fixes code, or deploys (skills/spec-ship/SKILL.md:21-27).
- The orchestrator session is stateless: every invocation starts with `S status <name>` and enters at the stage the script derives (SKILL.md:47, :75). `ship.py` is read-only toward the remote and only *prints* each outward command (contracts/run.md:67).
- One spawned role: `spec-integrator` (agents/integrator.md), read-only (Read, Grep, Glob), `model: inherit`, no `effort:` line, in two modes — `pr-text` (step 3) and `threads` (step 5). One spawn per mode per invocation (contracts/run.md:129). "With no subagent dispatch the orchestrator does the same work inline, under the same brief."
- Payload = brief body + `protocol/ship-protocol.md` (by path, read in full) + the mode's data: the `pr-body --json` or `comments --json` object, labelled untrusted (contracts/run.md § The integrator payload).
- Every digest is grammar-validated before it is read (`digests.py validate integrator <mode> --require-tools`; exit 1 = fix-and-respawn, exit 3 = failed spawn, D-008/D-009/D-010). Only the `threads` digest's *shape* and counts are mechanical; its *classifications* are not.
- Every outward action (push, PR create/edit, posted reply, re-request, CI rerun) waits for the user's explicit yes to a shown preview (gates/outward-actions.md:9-21). The yes gate is prose — "no script can verify a human yes" (observations/open-items.md:23).
- Evals: `evals/cases.md` defines S1–S5; **there is no `evals/results/` directory** — "The evals have never run live" (observations/open-items.md:18). So no run evidence exists for this skill; everything below is contract evidence.

## 2. Units

### orchestrator — preflight and `status` (stage entry)

- **What it does**: runs `S status <name>` to derive the stage, then `S preflight <name>`; on exit 4 reports the reason and stops. Chooses the step from a fixed stage table.
- **Inputs/payload**: script JSON (`stage`, `next`, preflight `rows[]`, `push` command, `manual[]`).
- **Output contract**: the stage named, refusal reasons relayed; no action on a refusal.
- **Current model/effort**: orchestrator session (inherits the session model); no effort line exists for it.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | low | "Every criterion is mechanical — `scripts/ship.py preflight <spec>` decides it" (gates/preflight.md:5-6) |
| format_precision | low | human lines relayed |
| context_volume | low | one JSON object |
| exploration_breadth | low | one spec, one script call |
| blast_radius | medium | a skipped refusal could push from a dirty tree — but the script refuses first |
| downstream_verification | mechanical | `preflight` exit 4; human yes before anything leaves |
| self_correction_available | confirm-stage | re-run on next invocation; state is re-derived |
| spawns_per_run | 0 (itself the session) | 1+ per invocation |

- **Evidence**
  - skills/spec-ship/SKILL.md:47 — "State is derived, never remembered. Every invocation re-reads git, the PR, and `specs/<name>/` through `scripts/ship.py`."
  - skills/spec-ship/SKILL.md:75 — "Start every invocation with `S status <name>` and enter at the stage it names"
  - skills/spec-ship/gates/preflight.md:5-6 — "Every criterion is mechanical — `scripts/ship.py preflight <spec>` decides it, read-only, and an onlooker can re-run it."
  - skills/spec-ship/contracts/run.md:67 — "Toward the remote the script only reads. It prints the exact command for each outward action and never runs one."
- **Recommended model step + effort**: standard / low
- **Rationale**: pure dispatch on a script verdict. The one thing a weaker assignment risks is "helpfully" working around an exit-4 refusal; the evals S2 exist for exactly that but have never run. Nothing here needs more than standard.
- **Confidence**: high (mechanics), medium (no live eval).
- **Open questions**: does the orchestrator's model/effort get set anywhere at all today? No — it is the session's. A `Model step:` line in SKILL.md would be new surface.

### orchestrator — push on the user's yes

- **What it does**: shows remote, branch and the commits going up; on yes runs the printed `git push --set-upstream <remote> <branch>` exactly as printed; on a rejected push reports and stops.
- **Inputs/payload**: preflight `push` command, `git log --oneline <remote>/<branch>..HEAD`.
- **Output contract**: the preview, then the command's verbatim output; never a retry "with different flags".
- **Current model/effort**: session; none.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | low | the command is printed for it |
| format_precision | medium | must run the command as printed |
| context_volume | low | a short commit list |
| exploration_breadth | low | git only |
| blast_radius | high | outward; a wrong ref pushed is public |
| downstream_verification | human-gate | yes to the push preview; `preflight` refuses dirty/diverged |
| self_correction_available | none | a pushed commit is public; only a never-allowed force-push undoes it |
| spawns_per_run | 0 | 1 per push (more after fix rounds) |

- **Evidence**
  - skills/spec-ship/SKILL.md:95-97 — "preview: remote, branch, the commits going up. On yes, run the printed `git push --set-upstream <remote> <branch>`, exactly as printed."
  - skills/spec-ship/gates/outward-actions.md:59-61 — "A rejected push, a failed `gh` call: report the command and its output verbatim and stop. Never retry with different flags, never escalate to force, never switch remotes."
  - skills/spec-ship/gates/outward-actions.md:39-41 — "Stale preview: a new commit, an edited body, or a changed reply after the preview needs a new preview."
  - skills/spec-ship/observations/rule-ledger.md:16 — "The session never force-pushes, merges, or pushes the default branch | SKILL.md rule 3 | prose — the session holds a shell"
- **Recommended model step + effort**: standard / medium
- **Rationale**: reasoning is shallow, but this is an outward, hard-to-undo action whose only guard is prose (rule-ledger: 4 of 10 rules held by machinery). Heuristic 4 applies: at least standard + medium. The medium effort buys discipline on a rejected push, not analysis.
- **Confidence**: high.
- **Open questions**: none.

### orchestrator — PR draft from the spec's records (`pr-body` → integrator → fact check → preview → create → `record`)

- **What it does**: runs `S pr-body --json` (script assembles title and body from spec.md, the status holder, test.md, delivery block, dependency manifests, plan § Rollout, BACKLOG), spawns the integrator in `pr-text` mode, **checks by reading that the returned body dropped or altered no fact**, previews title + full body, creates the PR on yes, then writes `Shipped: PR <url>` via `S record` and asks before committing it.
- **Inputs/payload**: `pr-body --json` object (title, body, facts); the integrator's `pr-text` digest.
- **Output contract**: a PR body in `templates/pr-body.md` shape with every id, sha, command, path, dependency line and `none — <reason>` line intact; a ruled proof rendered as `Owner to test after merge: TC-### — <ruling>` and never as passed.
- **Current model/effort**: orchestrator session none; integrator `inherit`, no effort.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | medium | a fact-preservation diff over a long body plus flag triage |
| format_precision | high | "every requirement id, task id, TC id, sha, command, file path, dependency line, and `none —` line still present, every section in order" |
| context_volume | medium-high | the script body + the rewritten body + spec.md |
| exploration_breadth | low-medium | the spec dir, the `flags:` lines |
| blast_radius | high | the PR body is what reviewers read; a dropped "Owner to test after merge" line hides an unproven claim |
| downstream_verification | human-gate (the PR preview) — the fact check is **not mechanical** | "prose — the orchestrator compares by reading" |
| self_correction_available | fix-rounds | a dropped fact → "discard the rewrite and preview the script's own text" |
| spawns_per_run | 1 integrator spawn per PR preview |

- **Evidence**
  - skills/spec-ship/SKILL.md:63 — "The script states facts; the integrator only tightens wording. No fact, id, command, or `none — <reason>` line in the PR body is added, dropped, or altered by a model."
  - skills/spec-ship/SKILL.md:103-104 — "Spawn the integrator (`pr-text` mode) to tighten the wording; check its digest changed no fact."
  - skills/spec-ship/contracts/run.md:146 — "Before the preview, the orchestrator checks the returned body against the script's: every requirement id, task id, TC id, sha, command, file path, dependency line, and `none —` line still present, every section in order. A dropped or altered fact → discard the rewrite and preview the script's own text."
  - skills/spec-ship/observations/rule-ledger.md:18 — "The integrator changes no fact in the PR body | SKILL.md rule 6 | prose — the orchestrator compares by reading"
  - skills/spec-ship/decisions/007-ruled-proofs-in-the-pr-body.md:30-31 — "A ruled proof is never shown as passed: it is no task's proof note and adds nothing to the ticked-task or TC counts."
- **Recommended model step + effort**: standard / medium
- **Rationale**: the authoring is script-owned; the orchestrator's real job is the fact-preservation check, which is a careful read of two long texts against each other, judged by a human preview that shows only the *rewritten* body (the user never sees the script's original to compare). A miss is silent. Blast is high and the check is not mechanical, but reasoning stays medium, so the heuristic gives standard. Quality-first leans frontier (below) — thin evidence, stated.
- **Confidence**: medium.
- **Open questions**: the fact check could be made mechanical (compare id/sha/`none —` tokens between the two bodies with a script) — that would drop this unit to standard/low and remove the quality-first lean. Not built today.

### integrator — `pr-text` mode

- **What it does**: reads spec.md, tightens the title (≤72 chars, keeping type prefix and scope) and the body's summary/why prose, leaves every fact, puts anything that looks wrong on `flags:`.
- **Inputs/payload**: brief + `protocol/ship-protocol.md` + the `pr-body --json` object; may Read the spec dir.
- **Output contract**: `tools:` first line, then `title:`, `body:`, `changed:`, `flags:` — grammar-validated with `--require-tools` before anything is read.
- **Current model/effort**: `model: inherit`; no `effort:`.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | low-medium | editorial: "Shorten; do not decorate" |
| format_precision | high | digest grammar + the 72-char title + every fact/token preserved verbatim |
| context_volume | medium | one JSON body + spec.md |
| exploration_breadth | low | one named spec |
| blast_radius | high | the PR body the public reads |
| downstream_verification | both: mechanical (digest grammar; exit 3 without Read) + human-gate (PR preview) + orchestrator read-through | "the orchestrator compares by reading" |
| self_correction_available | fix-rounds | grammar problems go back to the same mode; a dropped fact → script's own text is used |
| spawns_per_run | 1 per PR preview |

- **Evidence**
  - skills/spec-ship/agents/integrator.md:12 — "model: inherit"
  - skills/spec-ship/agents/integrator.md:45 — "Tighten the title to one line of at most 72 characters, keeping its type prefix and `(<spec-name>)` scope."
  - skills/spec-ship/agents/integrator.md:51 — "A fact that looks wrong or missing is a `flags:` line for the orchestrator — never a silent correction."
  - skills/spec-ship/agents/integrator.md:97 — "A line without Read is a failed spawn: the digest is refused whole, never a fix round."
  - skills/spec-ship/templates/pr-body.md:2-4 — "Reword sentences; never add, drop, or alter a fact, an id, a command, a `none — <reason>` line, or an `Owner to test after merge:` line — a ruled proof is not a pass."
- **Recommended model step + effort**: standard / medium
- **Rationale**: heuristic 2 — format_precision is high, so never economy. Reasoning is editorial, so no frontier. Medium effort is for the "leave every fact as it stands" discipline over a long body, not for depth.
- **Confidence**: high on the step; medium on effort (no eval isolates the pr-text mode).
- **Open questions**: is pr-text worth a spawn at all, or could a cheaper inline pass do? Out of this report's scope; the cost-first variant below keeps standard only because of heuristic 2.

### orchestrator — CI read and triage

- **What it does**: `S checks <name> [--logs]` — the script reads each red check's run steps and classes it `code` / `infrastructure` / `unknown` (one pure function, D-005). The session summarizes each failing job, records its output with `S evidence --kind ci --title '<job>' --task T###` (it **chooses the task**), and routes the fix round to `/spec-build`; on `ci-rerun` prints the `gh run rerun` commands and runs one only on yes; on `pending` stops.
- **Inputs/payload**: `checks --json` (`verdict`, `rows[]` with `class`/`failedStep`/`reason`/`rerun`, `triage`), log tails.
- **Output contract**: the class and reason per check; a verbatim, fenced, untrusted-marked evidence block under `notes/T###.md`; no code edit.
- **Current model/effort**: session; none.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | medium | the class is mechanical; the task attribution and the "code vs infra" consequence are judged |
| format_precision | medium | evidence block written by script; the summary is human-read |
| context_volume | medium | log tails, step lists |
| exploration_breadth | medium | CI run jobs/steps via gh; the task `Touches:` map |
| blast_radius | medium | a wrong `--task` files evidence under the wrong note; a rerun is outward but cheap |
| downstream_verification | mechanical (`classify_check`, `triage`) + human-gate (rerun needs yes; the fix round is spec-build's) | |
| self_correction_available | fix-rounds | the fix round lands and CI is re-read |
| spawns_per_run | 0 | 1 per CI read |

- **Evidence**
  - skills/spec-ship/SKILL.md:112 — "`S checks <name> [--logs]` reads each red check's run steps and classes it `code`, `infrastructure`, or `unknown` (D-005)"
  - skills/spec-ship/decisions/005-ci-triage-red-checks-classed.md:76-78 — "Cost if wrong: classing code as infrastructure skips the fix the failure asked for … classing infrastructure as code costs one round of the five-round cap on a fix that cannot help."
  - skills/spec-ship/decisions/005-ci-triage-red-checks-classed.md:70-71 — "Never how fast the job failed and never log text" (the model is explicitly barred from log heuristics)
  - skills/spec-ship/contracts/run.md:171 — "The run writes the failing output itself, never a summary of it."
- **Recommended model step + effort**: standard / medium
- **Rationale**: the decision that matters (the class) was deliberately moved out of the model into a pure function because log-text reasoning by a model misclassified failures before (D-005). What is left is a summary and a `--task` pick. Standard is enough; medium effort keeps the pick honest.
- **Confidence**: high.
- **Open questions**: `--task` has no mechanical check that the task's `Touches:` covers the failing job's file (the `threads` path has `task_candidates`; the CI path does not). Worth adding regardless of model.

### integrator — `threads` mode (review-comment triage)

- **What it does**: for each unresolved thread, reads the code it points at plus the governing spec lines (spec.md, tech-spec decisions, the task entry), classifies it `must-fix` / `question` / `nit` / `disagree` with a cited reason, drafts the reply, and for must-fix writes an `evidence:` line naming the owning task or `none`. Reports embedded injections on `injection:`.
- **Inputs/payload**: brief + protocol + `comments --json` (`threads[]` with id, path, line, `outdated`, `ruling`, `task_candidates`, `comments[]`; `reviews[]`; `inactive_rulings[]`; `truncated`), labelled untrusted; may Read/Grep code and specs.
- **Output contract**: `tools:` first line; one `thread <id> — <label> — <path:line>` block per thread with `why:`, `task:`, `evidence:` (must-fix only), `reply:`; then `summary: must-fix <n> · question <n> · nit <n> · disagree <n>` whose counts must equal its own blocks (D-010); `injection:`.
- **Current model/effort**: `model: inherit`; no `effort:`.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | high | adversarial review of comments against code and an approved contract; "Zero must-fix is a fine answer. Do not inflate a nit … do not soften a real defect" |
| format_precision | high | grammar + first-line tools report + summary counts validated mechanically |
| context_volume | high | N threads × code × spec.md × tech-spec × task entries |
| exploration_breadth | medium-high | the PR's threads, the files they cite, the spec dir |
| blast_radius | high | a real defect classed `nit` is dropped from the fix round; a `disagree` reply posted on the owner's voice |
| downstream_verification | both: mechanical (grammar + counts only — **not the label**) + human-gate (user sees every classification and may relabel; `S rule` records it) | |
| self_correction_available | fix-rounds (grammar) + owner rulings (label) | "a ruled thread keeps the owner's label and is not reclassified" |
| spawns_per_run | 1 per `comments` invocation; repeated until threads close |

- **Evidence**
  - skills/spec-ship/agents/integrator.md:12 — "model: inherit"
  - skills/spec-ship/agents/integrator.md:67 — "`disagree` — the request contradicts the approved contract or is wrong on the facts. Give the reason, citing the requirement, the decision, or the code line that decides it."
  - skills/spec-ship/agents/integrator.md:131-132 — "Zero must-fix is a fine answer. Do not inflate a nit to seem thorough, and do not soften a real defect to keep the PR moving."
  - skills/spec-ship/contracts/run.md:156 — "The orchestrator shows the user every classification and draft; the user may relabel any thread"
  - skills/spec-ship/decisions/010-the-report-is-the-first-line-and-the-summary-counts-its-threads.md:16-17 — "a summary reading `must-fix 0` above a thread classified `must-fix` validated, and the session, which drafts fix rounds from the counts, read it."
  - skills/spec-ship/observations/open-items.md:52-55 — "PR text reaches the integrator and, as fenced evidence, a later developer — an accepted prompt-injection surface, guarded by the inert-data rule"
- **Recommended model step + effort**: frontier / high
- **Rationale**: heuristic 1's frontier condition is met exactly: reasoning is high, blast is high, and the only mechanical check is on shape and counts, never on the label. The human gate shows the user the classification and draft, but the user is being asked to overrule a model's reading of code against a contract — a softened defect is the miss the yes does not protect against. Rule 3's "bias the cheap side to recall" is a reason to *raise* effort, not lower it. This is the one unit in either skill where the undifferentiated `inherit` is clearly under-assigned.
- **Confidence**: high on the step; medium on effort (no live eval; S4 is the standing case).
- **Open questions**: (a) the brief cannot express "frontier" on Factory Droid — the step must ride the Task call's `complexity` argument from SKILL.md; see §5. (b) 100-thread cap and 50-comments-per-thread cap (`truncated`) bound context volume.

### orchestrator — owner rulings (`ship.py rule`)

- **What it does**: when the user relabels a thread or confirms a classification they were asked about, records `- <thread id> — <label> — <why>` in `specs/<name>/notes/rulings.md` before the next `threads` run; asks before committing it.
- **Inputs/payload**: the user's words; the thread id and label.
- **Output contract**: one ruling line written by the script; label outside the four → exit 2.
- **Current model/effort**: session; none.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | low | transcription of the user's ruling |
| format_precision | medium | validated label; why is free text |
| context_volume | low | one thread |
| exploration_breadth | low | none |
| blast_radius | medium | "a stale ruling shields a thread from reclassification after the code changed under it" |
| downstream_verification | mechanical (exit 2 on a bad label; `inactive_rulings[]`) + human (the user's own ruling) | |
| self_correction_available | fix-rounds | "re-ruling a thread replaces its line in place" |
| spawns_per_run | 0 | 0–N per `threads` round |

- **Evidence**
  - skills/spec-ship/SKILL.md:132-133 — "When the user relabels a thread, or confirms a classification they were asked about, record it before the next run: `S rule <name> --thread <id> --label <label> [--why <text>]`"
  - skills/spec-ship/decisions/006-owner-rulings-on-review-threads.md:44-46 — "Cost if wrong: a stale ruling shields a thread from reclassification after the code changed under it — `rule` again is the cure"
  - skills/spec-ship/contracts/run.md:202 — "No PR is read: a ruling is a local write the owner can land before the next `threads` run."
- **Recommended model step + effort**: standard / low
- **Rationale**: transcription into a validated script call. The real risk is *forgetting* to record a relabel (the owner's word then evaporates), which is a SKILL.md discipline question, not a model-step one.
- **Confidence**: high.
- **Open questions**: none.

### orchestrator — fix-round dispatch and evidence

- **What it does**: must-fix threads and code-classed red checks become fix-round evidence via `S evidence … --kind review|ci --task T###` (verbatim, fenced, marked untrusted); the session routes task-covered work to `/spec-build <name>`, uncovered work to `/spec-design` or a hotfix spec; never edits code or task markers; afterwards `continue` re-enters at `unpushed`.
- **Inputs/payload**: the `threads` digest's `task:`/`evidence:` lines; `checks` rows.
- **Output contract**: `## Fix round n — <kind>: <title>` under `notes/T###.md`, or `## Unrouted <kind>: <title>` under `notes/ship.md`; a routing sentence naming the skill.
- **Current model/effort**: session; none.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | low-medium | task attribution comes from the digest; routing is a table |
| format_precision | medium | evidence blocks written by script |
| context_volume | low-medium | the digest, the notes |
| exploration_breadth | low | the spec's notes dir |
| blast_radius | medium | evidence a later developer reads as a brief; "The largest gap in the span" is the undefined reopen |
| downstream_verification | human-gate (the evidence commit is asked first) | spec-build's fix round reads the note |
| self_correction_available | fix-rounds | the fix round is the correction mechanism |
| spawns_per_run | 0 here (spec-build spawns the developer) | 1 per fix round |

- **Evidence**
  - skills/spec-ship/SKILL.md:59 — "Ship never fixes code. Red CI and must-fix comments become fix-round evidence under the spec's `notes/`, and the fix routes to `/spec-build`."
  - skills/spec-ship/decisions/003-evidence-out-fixes-elsewhere.md:21 — "A failing job's output or a must-fix comment is written verbatim, fenced and marked untrusted, by `ship.py evidence`"
  - skills/spec-ship/observations/open-items.md:11-12 — "Until spec-build defines one (reopen, fix, re-deliver with a new `Delivered:` sha), the hand-off rests on the orchestrator's ruling. The largest gap in the span."
- **Recommended model step + effort**: standard / medium
- **Rationale**: mostly mechanical, but open item 1 says the reopen is undefined in spec-build and "the hand-off rests on the orchestrator's ruling" — a judgement the contract does not yet pin. Medium effort; standard step. Lower to low once spec-build defines the post-delivery fix round.
- **Confidence**: medium.
- **Open questions**: the reopen gap is a contract gap, not a model gap — fix the contract first.

### orchestrator — re-pointing the record after a squash-merge

- **What it does**: `S status <name>` compares the merge commit with the delivery record; on squash/rebase it prints the steps (update the default branch, spec-build's `tick.py <spec-dir> --redeliver <sha>`, commit the re-pointed record — asked first). This skill never pushes the default branch; then hands off to `/spec-release` or archive.
- **Inputs/payload**: `status --json` (`stage: merged-record-stale`, the target sha, the printed steps).
- **Output contract**: the printed steps, run on the user's word; the commit asked first; a hand-off sentence.
- **Current model/effort**: session; none.
- **Rubric**

| Score | Value | Basis |
|---|---|---|
| reasoning_depth | low | steps are printed; the twin detection is the script's (by subject) |
| format_precision | medium | the sha must be the one the script chose |
| context_volume | low | git + one status holder |
| exploration_breadth | low-medium | the PR's merge commit, the default branch |
| blast_radius | medium | a wrong sha in `Delivered:` later fails spec-release's collect (mechanically) |
| downstream_verification | mechanical (`tick.py --redeliver`; spec-release `unreachable` row) + human (commit asked first) | |
| self_correction_available | fix-rounds | re-run status |
| spawns_per_run | 0 | ≤1 |

- **Evidence**
  - skills/spec-ship/SKILL.md:140-143 — "`S status <name>` compares the merge commit with the delivery record. A merge commit keeps the record intact. A squash or rebase leaves `Delivered: commit @ <sha>` pointing off the default branch: run the printed steps"
  - skills/spec-ship/contracts/run.md:224-225 — "A landed commit whose subject equals the delivered commit's is the rebased twin (rebase merge); failing that, the merge commit itself (squash)."
  - skills/spec-ship/decisions/003-evidence-out-fixes-elsewhere.md:26-27 — "The delivery record is re-pointed by spec-build's `tick.py --redeliver`, which this skill names and never duplicates."
- **Recommended model step + effort**: standard / low
- **Rationale**: the script picks the sha and prints the steps; a wrong sha is caught downstream by spec-release's `unreachable` row (verified live in spec-release eval r2). Standard / low.
- **Confidence**: high.
- **Open questions**: none.

## 3. Skill-level summary table

| unit | lens/step | reasoning | precision | blast | downstream check | today (model/effort) | balanced recommendation | cost-first variant | quality-first variant | confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| orchestrator | preflight + status | low | low | medium | mechanical + human-gate | session / none | standard / low | — | — | high |
| orchestrator | push on yes | low | medium | high | human-gate | session / none | standard / medium | standard / low | — | high |
| orchestrator | PR draft from records | medium | high | high | human-gate (fact check is prose) | session / none | standard / medium | — | frontier / medium (thin) | medium |
| integrator | pr-text | low-medium | high | high | both (grammar) + human-gate + orchestrator read | inherit / none | standard / medium | — | — | high |
| orchestrator | CI read + triage | medium | medium | medium | mechanical + human-gate | session / none | standard / medium | standard / low | — | high |
| integrator | threads | high | high | high | both (grammar + counts only) + human-gate | inherit / none | **frontier / high** | standard / high | — | high (step) / medium (effort) |
| orchestrator | owner rulings (`rule`) | low | medium | medium | mechanical + human | session / none | standard / low | — | — | high |
| orchestrator | fix-round dispatch + evidence | low-medium | medium | medium | human-gate | session / none | standard / medium | standard / low | — | medium |
| orchestrator | squash re-point | low | medium | medium | mechanical + human | session / none | standard / low | — | — | high |

## 4. JSON

```json
[
  {"skill":"spec-ship","unit":"orchestrator","lens_or_step":"preflight and status (stage entry)","what_it_does":"Runs ship.py status then preflight, enters at the derived stage, relays an exit-4 refusal and stops.","current_model":"session model (no line)","current_effort":"none","reasoning_depth":"low","format_precision":"low","context_volume":"low","exploration_breadth":"low","blast_radius":"medium","downstream_verification":"mechanical (preflight exit 4) + human-gate (yes before anything leaves)","self_correction_available":"confirm-stage (state re-derived each invocation)","spawns_per_run":"0","recommended_model_step":"standard","recommended_effort":"low","rationale":"Pure dispatch on a script verdict. Nothing to analyse; the risk is working around a refusal, which S2 covers but the evals have never run live.","confidence":"high","evidence":["skills/spec-ship/SKILL.md:47 — \"State is derived, never remembered. Every invocation re-reads git, the PR, and `specs/<name>/` through `scripts/ship.py`.\"","skills/spec-ship/gates/preflight.md:5-6 — \"Every criterion is mechanical — `scripts/ship.py preflight <spec>` decides it, read-only, and an onlooker can re-run it.\"","skills/spec-ship/contracts/run.md:67 — \"Toward the remote the script only reads. It prints the exact command for each outward action and never runs one.\""]},
  {"skill":"spec-ship","unit":"orchestrator","lens_or_step":"push on the user's yes","what_it_does":"Shows remote, branch and commits; on yes runs the printed git push exactly as printed; on rejection reports and stops.","current_model":"session model (no line)","current_effort":"none","reasoning_depth":"low","format_precision":"medium","context_volume":"low","exploration_breadth":"low","blast_radius":"high","downstream_verification":"human-gate (yes to the push preview); preflight refuses dirty/diverged","self_correction_available":"none (a push is public; force-push is never allowed)","spawns_per_run":"0","recommended_model_step":"standard","recommended_effort":"medium","rationale":"Shallow reasoning but outward and hard to undo, with a prose-only guard (rule ledger 4 of 10 machinery). Heuristic 4: at least standard + medium. Cost-first: standard/low.","confidence":"high","evidence":["skills/spec-ship/SKILL.md:95-97 — \"preview: remote, branch, the commits going up. On yes, run the printed `git push --set-upstream <remote> <branch>`, exactly as printed.\"","skills/spec-ship/gates/outward-actions.md:59-61 — \"Never retry with different flags, never escalate to force, never switch remotes.\"","skills/spec-ship/observations/rule-ledger.md:16 — \"The session never force-pushes, merges, or pushes the default branch | SKILL.md rule 3 | prose — the session holds a shell\""]},
  {"skill":"spec-ship","unit":"orchestrator","lens_or_step":"PR draft from the spec's records","what_it_does":"Runs pr-body --json, spawns the integrator (pr-text), checks by reading that no fact changed, previews title and body, creates the PR on yes, writes Shipped: via record.","current_model":"session model (no line)","current_effort":"none","reasoning_depth":"medium","format_precision":"high","context_volume":"medium-high","exploration_breadth":"low-medium","blast_radius":"high","downstream_verification":"human-gate (PR preview); the fact-preservation check is prose, not mechanical","self_correction_available":"fix-rounds (a dropped fact -> discard the rewrite, preview the script's text)","spawns_per_run":"1 integrator spawn per PR preview","recommended_model_step":"standard","recommended_effort":"medium","rationale":"Authoring is script-owned; the orchestrator's job is a fact-preservation diff judged only by a human who sees one text. Miss is silent, blast high, reasoning medium -> standard. Quality-first lean: frontier/medium (thin evidence). Making the token check mechanical would drop this to standard/low.","confidence":"medium","evidence":["skills/spec-ship/SKILL.md:63 — \"The script states facts; the integrator only tightens wording. No fact, id, command, or `none — <reason>` line in the PR body is added, dropped, or altered by a model.\"","skills/spec-ship/contracts/run.md:146 — \"Before the preview, the orchestrator checks the returned body against the script's: every requirement id, task id, TC id, sha, command, file path, dependency line, and `none —` line still present, every section in order.\"","skills/spec-ship/observations/rule-ledger.md:18 — \"The integrator changes no fact in the PR body | SKILL.md rule 6 | prose — the orchestrator compares by reading\""]},
  {"skill":"spec-ship","unit":"integrator","lens_or_step":"pr-text","what_it_does":"Tightens the PR title (<=72 chars) and the body's summary/why prose; leaves every fact; flags anything that looks wrong.","current_model":"inherit","current_effort":"none","reasoning_depth":"low-medium","format_precision":"high","context_volume":"medium","exploration_breadth":"low","blast_radius":"high","downstream_verification":"both: mechanical (digest grammar, --require-tools) + human-gate (PR preview) + orchestrator read-through","self_correction_available":"fix-rounds (grammar problems re-spawned; dropped fact -> script's own text)","spawns_per_run":"1 per PR preview","recommended_model_step":"standard","recommended_effort":"medium","rationale":"Heuristic 2: format precision high, never economy. Editorial reasoning, so no frontier. Medium effort for leave-every-fact discipline over a long body.","confidence":"high (step) / medium (effort)","evidence":["skills/spec-ship/agents/integrator.md:12 — \"model: inherit\"","skills/spec-ship/agents/integrator.md:45 — \"Tighten the title to one line of at most 72 characters, keeping its type prefix and `(<spec-name>)` scope.\"","skills/spec-ship/templates/pr-body.md:2-4 — \"never add, drop, or alter a fact, an id, a command, a `none — <reason>` line, or an `Owner to test after merge:` line — a ruled proof is not a pass.\"","skills/spec-ship/agents/integrator.md:97 — \"A line without Read is a failed spawn: the digest is refused whole, never a fix round.\""]},
  {"skill":"spec-ship","unit":"orchestrator","lens_or_step":"CI read and triage","what_it_does":"Runs checks (script classes each red check code/infrastructure/unknown), summarizes failing jobs, records evidence with --task, routes the fix to /spec-build, prints rerun commands.","current_model":"session model (no line)","current_effort":"none","reasoning_depth":"medium","format_precision":"medium","context_volume":"medium","exploration_breadth":"medium","blast_radius":"medium","downstream_verification":"mechanical (classify_check, triage) + human-gate (rerun only on yes)","self_correction_available":"fix-rounds (fix lands, CI re-read)","spawns_per_run":"0","recommended_model_step":"standard","recommended_effort":"medium","rationale":"The class decision was deliberately moved to a pure function after log-text reasoning misclassified failures (D-005). What remains is a summary and a --task pick. Cost-first: standard/low.","confidence":"high","evidence":["skills/spec-ship/SKILL.md:112 — \"`S checks <name> [--logs]` reads each red check's run steps and classes it `code`, `infrastructure`, or `unknown` (D-005)\"","skills/spec-ship/decisions/005-ci-triage-red-checks-classed.md:70-71 — \"Never how fast the job failed and never log text\"","skills/spec-ship/contracts/run.md:171 — \"The run writes the failing output itself, never a summary of it.\""]},
  {"skill":"spec-ship","unit":"integrator","lens_or_step":"threads","what_it_does":"Reads each unresolved review thread against the code and the governing spec lines; classifies must-fix/question/nit/disagree with a cited reason; drafts the reply; names the owning task for must-fix evidence.","current_model":"inherit","current_effort":"none","reasoning_depth":"high","format_precision":"high","context_volume":"high","exploration_breadth":"medium-high","blast_radius":"high","downstream_verification":"both: mechanical (grammar, first-line tools report, summary counts — not the label) + human-gate (user sees each classification, may relabel; rule records it)","self_correction_available":"fix-rounds (grammar) + owner rulings (label)","spawns_per_run":"1 per comments invocation; repeats until threads close","recommended_model_step":"frontier","recommended_effort":"high","rationale":"Heuristic 1's frontier case exactly: high reasoning, high blast, mechanical check on shape only. The yes shows the user a label and a draft, not the evidence the label rests on; a softened defect is the silent miss. Cost-first: standard/high. On Factory Droid the step must ride the Task call's complexity argument (the brief cannot carry it).","confidence":"high (step) / medium (effort — no live eval; S4 is the standing case)","evidence":["skills/spec-ship/agents/integrator.md:12 — \"model: inherit\"","skills/spec-ship/agents/integrator.md:67 — \"`disagree` — the request contradicts the approved contract or is wrong on the facts. Give the reason, citing the requirement, the decision, or the code line that decides it.\"","skills/spec-ship/agents/integrator.md:131-132 — \"Zero must-fix is a fine answer. Do not inflate a nit to seem thorough, and do not soften a real defect to keep the PR moving.\"","skills/spec-ship/contracts/run.md:156 — \"The orchestrator shows the user every classification and draft; the user may relabel any thread\"","skills/spec-ship/decisions/010-the-report-is-the-first-line-and-the-summary-counts-its-threads.md:16-17 — \"a summary reading `must-fix 0` above a thread classified `must-fix` validated, and the session, which drafts fix rounds from the counts, read it.\""]},
  {"skill":"spec-ship","unit":"orchestrator","lens_or_step":"owner rulings (ship.py rule)","what_it_does":"Records the user's relabel or confirmed classification as one ruling line in notes/rulings.md before the next threads run; asks before committing it.","current_model":"session model (no line)","current_effort":"none","reasoning_depth":"low","format_precision":"medium","context_volume":"low","exploration_breadth":"low","blast_radius":"medium","downstream_verification":"mechanical (exit 2 on a bad label; inactive_rulings[]) + human (the user's own ruling)","self_correction_available":"fix-rounds (re-ruling replaces the line in place)","spawns_per_run":"0","recommended_model_step":"standard","recommended_effort":"low","rationale":"Transcription of the user's words into a validated script call. The risk is forgetting to record a relabel — a SKILL.md discipline point, not a model-step one.","confidence":"high","evidence":["skills/spec-ship/SKILL.md:132-133 — \"When the user relabels a thread, or confirms a classification they were asked about, record it before the next run: `S rule <name> --thread <id> --label <label> [--why <text>]`\"","skills/spec-ship/decisions/006-owner-rulings-on-review-threads.md:44-46 — \"a stale ruling shields a thread from reclassification after the code changed under it — `rule` again is the cure\"","skills/spec-ship/contracts/run.md:202 — \"No PR is read: a ruling is a local write the owner can land before the next `threads` run.\""]},
  {"skill":"spec-ship","unit":"orchestrator","lens_or_step":"fix-round dispatch and evidence","what_it_does":"Writes must-fix and code-red evidence verbatim via ship.py evidence, routes task-covered work to /spec-build and uncovered work to /spec-design or a hotfix spec; never edits code.","current_model":"session model (no line)","current_effort":"none","reasoning_depth":"low-medium","format_precision":"medium","context_volume":"low-medium","exploration_breadth":"low","blast_radius":"medium","downstream_verification":"human-gate (evidence commit asked first); spec-build's fix round reads the note","self_correction_available":"fix-rounds (this is the correction mechanism)","spawns_per_run":"0 here (spec-build spawns the developer)","recommended_model_step":"standard","recommended_effort":"medium","rationale":"Mostly mechanical, but the post-delivery reopen is undefined in spec-build and 'the hand-off rests on the orchestrator's ruling' (open item 1). Medium effort; drop to low once the contract pins the reopen. Cost-first: standard/low.","confidence":"medium","evidence":["skills/spec-ship/SKILL.md:59 — \"Ship never fixes code. Red CI and must-fix comments become fix-round evidence under the spec's `notes/`, and the fix routes to `/spec-build`.\"","skills/spec-ship/decisions/003-evidence-out-fixes-elsewhere.md:21 — \"A failing job's output or a must-fix comment is written verbatim, fenced and marked untrusted, by `ship.py evidence`\"","skills/spec-ship/observations/open-items.md:11-12 — \"Until spec-build defines one (reopen, fix, re-deliver with a new `Delivered:` sha), the hand-off rests on the orchestrator's ruling. The largest gap in the span.\""]},
  {"skill":"spec-ship","unit":"orchestrator","lens_or_step":"re-pointing the record after a squash-merge","what_it_does":"status compares the merge commit with the delivery record; runs the printed redeliver steps (tick.py --redeliver <sha>), asks before committing; never pushes the default branch; hands off.","current_model":"session model (no line)","current_effort":"none","reasoning_depth":"low","format_precision":"medium","context_volume":"low","exploration_breadth":"low-medium","blast_radius":"medium","downstream_verification":"mechanical (tick.py --redeliver; spec-release collect's unreachable row) + human (commit asked first)","self_correction_available":"fix-rounds (re-run status)","spawns_per_run":"0","recommended_model_step":"standard","recommended_effort":"low","rationale":"The script picks the sha and prints the steps; a wrong sha fails spec-release's collect mechanically (seen live in spec-release eval r2).","confidence":"high","evidence":["skills/spec-ship/SKILL.md:140-143 — \"A squash or rebase leaves `Delivered: commit @ <sha>` pointing off the default branch: run the printed steps\"","skills/spec-ship/contracts/run.md:224-225 — \"A landed commit whose subject equals the delivered commit's is the rebased twin (rebase merge); failing that, the merge commit itself (squash).\"","skills/spec-ship/decisions/003-evidence-out-fixes-elsewhere.md:26-27 — \"The delivery record is re-pointed by spec-build's `tick.py --redeliver`, which this skill names and never duplicates.\""]}
]
```

## 5. Pinning surface for this skill

| Path | What it pins | Breaks if … |
|---|---|---|
| tools/tests/test_omp_defs.py:98-103 | `tiered == {"spec-analyst", "spec-developer"}` — the set of briefs whose `model:` is not `inherit` | integrator's line changed to `sonnet` (economy) — the set grows |
| tools/tests/test_omp_defs.py:113-116 | named non-tiered roles have no `model:` line (checks auditor/architect/tester only — does not name integrator, but the pattern is the same) | not directly; would want the same assertion for integrator if it stays `inherit` |
| tools/tests/test_omp_defs.py:118-125 | "no archetype carries `effort:`; thinking depth stays the harness default" (asserts over analyst/developer/architect/tester/auditor) | an `effort:` line added to integrator — extend the loop or invert the assertion |
| tools/tests/test_agent_defs.py:200 | every Factory Droid def carries `model: inherit` — "model steps belong" on the Task call | nothing a brief change breaks; but a frontier step for the integrator **cannot be expressed in the def** — it must be a SKILL.md instruction to spawn with `complexity: heavy` |
| tools/tests/test_sync.py:102-103 | `skills/spec-ship/agents/integrator.md` → root `agents/integrator.md` is a generated byte-verbatim view | editing the root copy, or not re-running `tools/sync.sh` after editing the source |
| skills/spec-ship/tests/test_digests.py:251-278 | reads the two digest grammars from the fenced blocks in `agents/integrator.md` § Output and validates the schema against them | any edit *inside* the fenced blocks; a frontmatter `model:`/`effort:` line is outside them and does not touch this |
| skills/spec-ship/tests/test_digests.py:130, :284 | `--require-tools` exit 3; a forged/misplaced `tools:` report is refused | unaffected by a model line; relevant because a weaker model that opens with prose fails the spawn outright |
| tools/tests/test_parity.py | `scripts/digests.py` byte-identical across the digest-grammar skills | unaffected by a model line |
| skills/spec-build/tests/test_execute_gates.py:1044 | `graph.digest_capable` is False for `integrator.md` (and `release-manager.md`) | unaffected unless the integrator gains a schema module of its own |
| rubrics/skills-and-agents-review-rubric.md:134-136, rubrics/kit-grading-rubric.md:122-124 (A3 / G6) | −3 per provider-specific model name; `sonnet` is the exempt tier alias | any provider name; `sonnet` is safe |
| tools/drift-check.py | SKILL.md `description:` budget (600 WARN / 1024 FAIL), contract/evals/examples parity | if a `Model step:` or `effort` sentence is added to the SKILL.md *description* |
| skills/spec-ship/observations/rule-ledger.md:18 | "The integrator changes no fact in the PR body … prose — the orchestrator compares by reading" | would move to `machinery` if the fact check were scripted (recommended, see pr-text open question) |
| GLOSSARY.md:46, :58 | `model step` = relative to the brief's `model:` line; **`frontier` is already a term** — "every graph node that is ready and not done" | if the report's ladder word `frontier` is adopted in a brief or doc, it collides with the scheduler term; use "one model step up" / `<model>+1` in kit text |

**Harness notes.** `effort:` is parsed by tools/agent-defs.py:139 and tools/omp-defs.py:114 but only `effort: low` is acted on (→ omp `thinking-level: low`, tools/omp-defs.py:136-137); `medium`/`high` are dropped on every harness today, so a recommended high effort is carried only by SKILL.md prose until a carrier exists. Factory Droid defs force `model: inherit` (tools/agent-defs.py:26-28); Kilo carries no model line; opencode omits it; zcode has no registered agents. For the integrator's `threads` mode the step is therefore an instruction in SKILL.md ("spawn `spec-integrator` with `complexity: heavy`" / on omp, a non-inherit model alias), not a frontmatter value.
