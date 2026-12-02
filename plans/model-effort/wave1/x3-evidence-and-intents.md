# Recorded evidence and planning intents bearing on per-role model/effort

Repo `/Users/lnmtan/Projects/others/SpecDevKit` at `66610a0` (main, clean tree), inspected 2026-12-01, read-only.
**UNVERIFIED** marks a claim that no record establishes. Line numbers are file lines at HEAD unless a commit is named.

How this was gathered: read all eight intents, seven `evals/cases.md`, all 30 `evals/results/*.md`, all 14 `observations/*.md`, the ADRs named below, `CHANGELOG.md` (grep), `telemetry.py`, `retro.py`, both rubrics, `tools/evals.py`, `tools/grade.py`, `tools/omp-defs.py`, `tools/agent-defs.py`, `HARNESS-FACTS.md`, `GLOSSARY.md`, `rules/agent-limits.md`. Git was read with `log`/`show`/`diff`/`ls-tree`/`grep` only. Because the kit's own records point outside the repo, three more things were read without writing: the local telemetry store `~/.spec-dev-kit/telemetry/*.jsonl` (tallied by event and payload key only), the surviving scratch repos of the 2026-11-27 eval runs under `/tmp/sdk-eval/` (three run ledgers, three `retro.md`, the orchestration logs), and the `model:`/`tools:` lines of the kit's installed agent defs. Not run: `tools/sync.sh`, `tools/evals.py`, `tools/grade.py`, any test suite. Freshness in §2 was computed by replicating `surface_hash` (`tools/evals.py:173`) read-only.

**Headline findings** (evidence in the sections named):

1. No per-role model or effort assignment has ever been decided from evidence. The only decisions are D-012 and D-016 (both 2026-09-13), argued from cost and role character with no run behind them. The owner's own intent says it: "So a brief's `model:` line is set by taste, and plan item 1.1's round-4 step up has no evidence behind the step it chose." (`plans/intents/model-scorecard/intent.md:28-29`). None of the eight planning intents records an owner decision; all are ungrilled drafts (§1).
2. Nothing in the repo records the model that answered a role. 0 of 30 eval results mention a model or harness (§2.2); 0 of 42,331 local telemetry events mention a model (§5.2); every ledger row's `model` is the brief's own frontmatter line (§2.4, §5.3). The only model names anywhere are `Co-Authored-By` trailers on 24 orchestrator commits (§4.10).
3. The recorded evidence is almost all "everything passed": 28 of 34 cases recorded, 138 of 139 latest criteria pass; the single fail (spec-release r3 C3) is a flow defect. The one role-quality signal ever recorded is spec-review e2 (2026-10-04), where the quality lens under-rated a seeded defect; it was fixed by recalibrating the brief, not the model (§2.3).
4. No recorded run has ever gone past fix round 1 on any role, and in every ledger and telemetry row the round count is 0. The round-4 model step (plan item 1.1; D-051, D-068, D-087) is wired and test-pinned, has never run live, and nothing would record which model ran it (§2.4, §2.5, §7.2).
5. `effort:` has no history to lean on: the monolith's two `effort: low` lines were removed at D-036 (2026-10-10) and a test now pins that no archetype carries one (§4.5).
6. The brief's `model:` line reaches a spawn on only some harnesses (as written on Claude Code and agy, as `@smol` on omp, dropped on Droid, opencode and Kilo). On this machine no kit droid is installed, and the 2026-11-27 ledgers show the "developer" digest came back from an agent holding tools the `spec-developer` brief does not grant (§2.4, §4.8).
7. Changing any brief stales that skill's stamped eval results and trips one test and one grader check that pin today's assignment (§4.9, §7.3).

---

## 1. Planning intents (8) — what each wants; the model/routing-relevant asks quoted

All eight are `plans/intents/<name>/intent.md`, added by `633ec85` (2026-11-27), each `**Created**: 2026-11-26` with a `**Baseline** … @ 91b226a`. Each opens: "A draft, seeded unattended from `plans/kit-hardening.md` …: no grill has run and nothing below is closed. Every line under § Questions is a live marker for the owner" (e.g. `model-scorecard/intent.md:12-15`), and each closes with "## Scope out — Nothing yet" and "## Assumptions — None yet". So they hold owner-facing open questions, not owner decisions.

| Intent | Type / Effort | Baseline @ 91b226a | Seeded from | Bearing on per-role model / effort |
|---|---|---|---|---|
| `model-scorecard` | feature / standard | spec-build 0.2.0 · spec-design 0.1.2 | plan § 6.2 | **Direct** — the evidence vehicle for model choice per role and the round-4 step |
| `routing-evals` | feature / standard | spec-dev-kit 0.1.1–0.2.0 | plan § 5 row 5.6 | **Adjacent** — asks which model runs eval cases and whether a verdict is stable across models |
| `repo-lessons` | feature / large | spec-build 0.2.0 · spec-review 0.1.1 | plan § 6.1 | Adjacent — which roles' payloads carry lessons, payload weight, what `retro.py` proposes from |
| `async-human-gates` | feature / large | spec-build 0.2.0 · spec-ship 0.1.1 · spec-release 0.1.1 | plan § 5 row 5.2 | None (one mention of plan item 3.3's run budgets) |
| `spec-incident` | feature / standard | spec-define 0.1.2 | plan § 5 row 5.3 | None |
| `maintenance-flow` | feature / standard | spec-define 0.1.2 | plan § 5 row 5.4 | None (cites the analyst's "evidence, never recommendations" rule) |
| `spec-status-router` | feature / standard | spec-dev-kit 0.1.1–0.2.0 | plan § 5 row 5.1 | None |
| `spec-triage` | feature / standard | spec-define 0.1.2 · spec-discover 0.1.1 | plan § 5 row 5.5 | None ("a model's judgment" as a ranking option only) |

### 1.1 `model-scorecard` — verbatim

Problem (`plans/intents/model-scorecard/intent.md:19-29`):

> "From the provenance ledger (2.4): fix-round rate, BLOCK rate, pending-proof rate by role and model — the evidence for model choice per role and for the escalation in 1.1."
> (`plans/kit-hardening.md:178-181`.)

> The ledger exists and nothing reads it across specs. Every orchestrator event is a row in `specs/<name>/runs/ledger.jsonl` (spec-design D-075), and `retro.py` folds one spec's rows into a table for humans (`skills/spec-build/scripts/retro.py:120-125`); no command answers "which model took fewer fix rounds as the developer". So a brief's `model:` line is set by taste, and plan item 1.1's round-4 step up has no evidence behind the step it chose.

Audience (`:31-37`):

> - The owner setting each brief's `model:` line — needs the three rates by role and by model across specs; today the ledger holds the rows and nothing aggregates them.
> - The kit author calibrating the round-4 escalation (plan item 1.1) — needs to know whether the model one step up did better; today `retro.py` folds the ledger per spec, and only for humans.

Constraints that bear on it (§ Constraints):

> - Scout-verified — the ledger records the request, never an agent's claim (D-075): each `wave` row carries role, lens, payload sha, docset fingerprint, `model=brief_model(item)` — the brief frontmatter's `model:` or `inherit` — and the `--harness` name (`skills/spec-design/scripts/graph.py:1435-1440`, `:1716-1722`; GLOSSARY "run ledger").
> - The field set is closed: `ledger_row` raises on a field outside LEDGER_FIELDS (`skills/spec-design/scripts/specstate.py:652-654`, `:737-743`) — a new event or field is an amendment to D-075.
> - Review findings are counted in local telemetry — "counts, node names, exit codes and paths — never user prose, code, or secrets" (`skills/spec-build/scripts/telemetry.py:4-6`, `:10-12`) — not in the ledger, and keyed by no model.

Questions (§ Questions, `:72-94`; Q1 starts at `:76`):

> - [NEEDS CLARIFICATION: which model name does a scorecard key on — the requested one the ledger records (a brief's `model:` or `inherit`), or the model that answered, which no row records? Does D-075 gain a recorded answer model, and from what source that is not an agent's claim?]
> - [NEEDS CLARIFICATION: where do the three rates come from — the ledger's `mark.py` rows, the task markers and notes `retro.py` reads, the auditor's digest count, local review telemetry — and which of them can be joined to a model at all? Whether the scorecard is a ledger reader or a join of four records hangs on it.]
> - [NEEDS CLARIFICATION: what is the numerator of a "BLOCK rate" — the auditor's digest count at the approve gate (`skills/spec-build/scripts/freeze.py:36-42`), or spec-review's own findings — and does it exist at both tiers?]
> - [NEEDS CLARIFICATION: what is the unit of a rate — a task (its fix rounds), a `wave` row (one digest), a run — and how is a task with no digest joined to a model, as in fast mode or a single-agent run?]
> - [NEEDS CLARIFICATION: is the scorecard per repo — one spec's ledger, or every ledger under `specs/`, `archive/` included — or across repos; and how does it ever leave the repo under the telemetry rule (local, content-free)?]
> - [NEEDS CLARIFICATION: how many runs make a rate — a minimum sample before one is shown — and does the scorecard feed plan item 1.1's escalation by itself, or only as evidence a human reads?]

FR and NFR seeds (`:110-121`):

> - **FR-001**: The scorecard shall read the run ledgers under `specs/` and report, per role and per recorded model, the fix-round rate, the BLOCK rate and the pending-proof rate.
> - **FR-002**: WHEN a rate rests on fewer runs than the minimum the owner sets, the scorecard shall say so beside the rate.
> - **FR-003**: The scorecard shall name a row's model by what the ledger recorded, never by an agent's claim.
> - **FR-004**: The scorecard shall append nothing to any ledger.
> - **FR-005**: The scorecard shall output counts and names only — no payload text, no code, no secrets.
> - **NFR seeds**: privacy (content-free output — counts and names only, the telemetry rule) and reliability (a rate is reproducible from the ledgers it names); their bounds are the owner's at the grill.

Reading for the pending decision: the intent's FR-001 is exactly "aggregate rates by role and model", and its Q1 is exactly the blocker this report confirms — the ledger has only the requested model. A per-role assignment locked now would be a third taste decision; if the owner wants it evidence-based, the scorecard's Q1 (record the answering model) has to be answered first, or the assignment has to be labelled provisional until it is.

### 1.2 `routing-evals` — verbatim where it bears on model

Problem (`plans/intents/routing-evals/intent.md:19-27`):

> "5.6 Routing evals" — "cases where similar wording must land in different skills (discover vs define vs design)" — feeds "descriptions (1.6)".
> (`plans/kit-hardening.md` § 5, the row's three cells.)

> Plan item 1.6 trimmed four descriptions to "trigger phrases + the 'not for' boundary" (`plans/kit-hardening.md:61-66`). Nothing checks that the boundary works. The `descriptions` drift-check set measures length alone — a 600-char budget and a 1024-char loader cap (`tools/drift-check.py:83-84`, `:369`) — so two skills can answer to the same ask and every gate stays green.

The model-bearing question (`:87-89`):

> - [NEEDS CLARIFICATION: which model or models run the cases, and is a routing verdict stable across them — given that `evals.py validate` records verdicts from one transcript per run? Whether a verdict is evidence about the description or about the model hangs on it.]

Seeds that presume a model field the carrier does not have (`:103-104`, `:110-112`):

> - **FR-002**: WHEN a routing case is run, the system shall record, per wording, which skill it landed in.
> - **NFR seeds**: observability (a recorded verdict names the wording, the skill it landed in and the model that answered) and reliability (a verdict is reproducible from its transcript); their bounds are the owner's at the grill.

`tools/evals.py` has no model field today (§2.2), so that NFR seed is new carrier work. Routing evals are about skill descriptions, not role briefs; they matter here only as the other planned place that would record "the model that answered".

### 1.3 The other six, one paragraph each

**`repo-lessons`** (`plans/intents/repo-lessons/intent.md`, Effort large) wants `retro.py` to propose `specs/LESSONS.md` entries from a spec's own records, a human to accept them at a gate, and accepted lessons injected into payloads through the path `kit-rules.py` uses. Model-adjacent: it asks "which payloads carry lessons — every role's, read-only reviewers included; only the two roles whose carriers `kit-rules.py` injects (developer, review-fixer); or, per lesson, a named role?" (`:84-86`); what `retro.py` proposes from ("fix-round signatures, the deviations …, parked items"), which overlaps the scorecard's data; a payload-weight bound ("performance (payload weight — a bound on the lessons block per payload)", `:122-123`); and the native-spawn caveat that "under `--native-agents` the brief is the registered agent type's system prompt and the payload 'carries the inputs, lenses, and protocol only'" — anything that rides only the brief never reaches a native spawn as payload text.

**`async-human-gates`** (Effort large) wants a gate's preview posted where the owner reads it and a resume on a verified approval for approve, tick-commit, ship and release previews. Nothing on models; one adjacent question: "how long may a gate wait before the run parks for good? Whether plan item 3.3's run budgets cover the wait hangs on it." (`:95-96`).

**`spec-incident`** (standard) wants an alert, log excerpt or postmortem turned into one `**Type**: hotfix` intent with evidence attached and secrets refused. Nothing on models, effort or routing.

**`maintenance-flow`** (standard) wants a dependency or CVE audit's output turned into grouped `**Type**: upgrade` intents. Nothing on models; it cites the analyst's rule as a constraint on ranking ("evidence, never recommendations", `skills/spec-define/SKILL.md:73-78`).

**`spec-status-router`** (standard) wants one command that joins `graph.py`, `ship.py status` and `release.py status` and names the next skill per spec. Nothing on models.

**`spec-triage`** (standard) wants `specs/BACKLOG.md` parked items read, ranked, merged on show and promoted into intake. Its only model mention is a ranking option — "a mechanical rule … or a model's judgment" — not a tier statement.

### 1.4 `plans/kit-hardening.md` — where it went and what it said about models

It is **not at HEAD**: `git ls-tree -r --name-only HEAD -- plans/` lists only the eight intent files. History (`git log --oneline -- plans/`):

- `91b226a` 2026-11-25 "docs(plans): add the kit hardening plan for skills, agents, and anonymous-agent SDLC" — 190 lines, the round-1 plan (trailer: Claude Opus 5.5).
- `5d551ad` 2026-11-26 "docs(plans): replace the kit hardening plan with the round-2 review fixes" — 163 lines, the round-2 plan (trailer: Claude Opus 5.5).
- `633ec85` 2026-11-27 "fix(kit): the review findings and the follow-through wording" — deletes `plans/kit-hardening.md` (−163) and adds the eight intents under `plans/intents/` (moved from `specs/<name>/intent.md`, per round-2 item C4: "They carry six open markers each and a baseline of the parent commit, so they can never be green and drop `tools/grade.py`'s spec-define dogfood to 1/9."). That commit also says "the specs/ tree is gone".

Read them with `git show 91b226a:plans/kit-hardening.md` and `git show 5d551ad:plans/kit-hardening.md`. The intents' citations (`:178-181`, `:173-176`, `:61-66`) resolve against the **91b226a** text (headings at `:18`, `:39`, `:61`, `:103`, `:139`, `:173`, `:178`), so they are dangling at HEAD.

Round-1 items on models, verbatim (`91b226a:plans/kit-hardening.md`):

> ### 1.1 Wire the round-4 model escalation
> - **Gap**: `agents/developer.md` pins `model: sonnet`; `mark.py` prints `round 4: spawn one tier up`, but no payload carries a model, so a `--native-agents` spawn runs on the frontmatter model.
> - **Do**: `graph.py --emit-spawns` writes a `Model:` line (and the emit line names it) on a round-4 payload; SKILL.md § Fix rounds says how to honor it per harness (spawn-time override, or general agent).
> - **Accept**: a test emits a round-4 payload and asserts the line; `HARNESS-FACTS.md` gains an assumption row per harness that cannot override a registered agent's model.

> ### 1.2 Make the fix-cap arithmetic say one thing
> - **Gap**: "at most 5 per task" (`rules/agent-limits.md`), but round 4 failing writes `(fix 5/5)` and the engine never re-spawns — four attempts run.
> - **Do**: pick one — "4 attempts; `5/5` is the stop marker" in the budget text, or let round 5 run. Update `agent-limits.md`, spec-build SKILL.md, `mark.py` docstring together.
> - **Accept**: wording and `graph.FIX_CAP` behavior agree; a test pins the number of spawns before the cap stop.

> ### 1.3 Disambiguate "tier"
> - **Gap**: `Tier: tiny|full` (spec size) and "capability tier" (model strength) share a word.
> - **Do**: rename the model sense (e.g. "model step") in briefs, SKILL.md, `mark.py` output; add both terms to `GLOSSARY.md`.

> ### 2.4 Provenance ledger
> - **Gap**: no record of which role, model, harness, and payload produced an artifact — outputs cannot be audited, reproduced, or compared across models.
> - **Do**: every digest file carries a provenance line (role, lens, model, harness, payload sha, input fingerprint, run id); an append-only `specs/<name>/runs/` ledger written by the orchestrator scripts, never by agents.

> ### 3.3 Run budgets for unattended spans
> - **Gap**: telemetry counts events only; no ceiling on an unattended execute run.
> - **Do**: per-run and per-spec limits (spawns, wall-clock, tokens where the harness reports them) that park `AWAITING HUMAN`.

> ### 6.2 Per-role, per-model scorecard
> - From the provenance ledger (2.4): fix-round rate, BLOCK rate, pending-proof rate by role and model — the evidence for model choice per role and for the escalation in 1.1.

(Also 4.1: "Accept: live evals in `evals/cases.md` re-recorded green."; 6.1 is the `repo-lessons` intent.)

Status at HEAD, verified by the presence of the landing ADR or commit:

| Plan item | Status | Landed as |
|---|---|---|
| 1.1 round-4 `Model:` line | built | spec-design D-068, spec-build D-051; headless honouring in D-087 (`a35bbe2`, 2026-11-27) |
| 1.2 fix-cap arithmetic | built | spec-build D-051: "Four attempts; `(fix 5/5)` is the stop marker" |
| 1.3 tier → model step | built | spec-build D-052, spec-design D-070, `GLOSSARY.md:45-46` |
| 1.6 trim descriptions | built | lengths recorded in `routing-evals/intent.md` § Constraints |
| 2.4 provenance ledger | built | spec-design D-075, spec-build D-055 (records the request only — see §5.3) |
| 3.3 run budgets | built | spec-design D-080, D-089; spec-build D-069. Tokens deliberately excluded (§5.4) |
| 4.1 re-record evals | built | `cde37dc` |
| 6.1 repo lessons | **not built** | `plans/intents/repo-lessons/intent.md` |
| 6.2 scorecard | **not built** | `plans/intents/model-scorecard/intent.md` |

Round-2 items on models (`5d551ad:plans/kit-hardening.md`):

> ### C1 Headless `--run` honors or refuses the model step
> - `graph.py` runner substitution has no `{model}`; round 4 runs on the same model silently. Add a `{model}` placeholder; a runner template without it stops `AWAITING ORCHESTRATOR` on a round-4 payload rather than spending the round.

> - **F4** Attempt wording: "four rounds spawn, the fifth failure stops" everywhere (`rules/agent-limits.md`, developer.md, `MODEL_STEP_LINE`, D-051 title).
> - **F5** Note the spec-design D-077 gap in `decisions/INDEX.md`; fix "tiered spawn" at `HARNESS-FACTS.md:62`.
> - **F6** Re-record the live evals (the round-1 4.1 acceptance, and the seven results D-067 marks stale); decide the VERSION/CHANGELOG bump.

C1 → D-087; F4 → D-051 title and `rules/agent-limits.md:15-25`; F5 → `HARNESS-FACTS.md:63` now says "model step"; F6 → `be29197` + `cde37dc`, bump in `a756197`.

### 1.5 What this means for the pending decision

- **Already decided by the owner:** nothing per role beyond D-012 and D-016, and nothing on effort since the two `effort: low` lines were folded away (§4.5).
- **Do not duplicate:** aggregating ledger rates by role and model is `model-scorecard` FR-001; routing stability across models is `routing-evals` Q6; adding a recorded answering model is an amendment to D-075 that `model-scorecard` Q1 already owns; the VERSION/CHANGELOG bump (round-2 F6) is done.
- **Open and material to the decision:** `model-scorecard` Q1 (requested vs answering model) decides whether any future ledger can validate a per-role choice at all; Q6 (minimum sample) — the kit has 5 implementer digests with a ledger row in total (§2.4).
- The round-4 step's wiring is complete, but the question it exists to answer ("whether the model one step up did better", `model-scorecard/intent.md:35-37`) is untouched, and no record would show which model ran round 4 (`GLOSSARY.md:23`: the ledger records "the brief's `model:` — that line itself, never the `<model>+1` a `--runner` template's `{model}` carries on the model-step round").

---

## 2. Recorded eval evidence — per skill: cases, results, model/harness recorded?, notable notes (quoted)

### 2.1 Corpus at HEAD

| Skill | Cases | Result files | Cases with ≥1 result | `surface:` stamp | State at HEAD | Latest criteria | Model / harness recorded |
|---|---|---|---|---|---|---|---|
| spec-build | 6 (E4–E9) | 6 | 6/6 | e4–e6 none; e7–e9 `b71105672968` | 3 unstamped, 3 fresh | 38/38 pass | no |
| spec-design | 5 (E1, E2, E3, E7, E8) | 5 | 5/5 | none | 5 unstamped | 27/27 pass | no |
| spec-define | 3 (I1–I3) | 3 | 3/3 | none | 3 unstamped | 14/14 pass | no |
| spec-discover | 5 (B1–B5) | 6 (B1 twice) | 5/5 | none | 6 unstamped | 17/17 pass | no |
| spec-review | 6 (E1–E6) | 6 (E2 twice) | 5/6 — E6 none | none | 6 unstamped | 23/23 pass (latest E2) | no |
| spec-ship | 5 (S1–S5) | 0 | 0/5 | — | none | — | — |
| spec-release | 4 (R1–R4) | 4 | 4/4 | `be9cec96860c` | 4 fresh | 19/20 (r3 C3 fail) | no |
| **Total** | **34** | **30** | **28** | | **7 fresh, 21 unstamped, 0 stale** | **138/139** | **no** |

The 7 fresh / 21 unstamped / 138-of-139 figures match the recording commit's message (`cde37dc`: "Corpus: 28 recorded / 7 fresh / 0 stale, 138/139 criteria"). All 34 cases are conversational (`**Run**: session: …`), so `evals.py run` has recorded nothing for any of them.

### 2.2 What a result records — and does not

`render_results` (`tools/evals.py:249-274`) writes exactly: `selector`, `date`, `kind`, `source`, `repo`, `surface` (only since `5eb2a32`, 2026-11-13), `recorded via`, then `## Verdicts` (`- C<n>: pass|fail — evidence`) and `## Findings` (only `fail` verdicts and check/observer contradictions, built in `cmd_validate`, `tools/evals.py:356-418`). There is no field for a model, a harness, a thinking level, a spawn type or a duration.

A grep of all 30 result files for `opus|sonnet|haiku|claude|gpt|glm|gemini|deepseek|qwen|kimi|@smol|thinking|effort|\bmodel\b|harness` returns **no match**.

`- repo:` is not where the case ran: `repo_context()` (`tools/evals.py:206-216`) reads `remote.origin.url` with `cwd=ROOT` (`:212`), so every stamped result says `repo: https://github.com/tanlnm512/SpecDevKit.git`, the kit's own remote. Known and disclosed: `skills/spec-design/observations/open-items.md:15-19` ("grade.py's S4 "real-repo result" points are earned by that label, not by where the case ran").

### 2.3 Per skill

**spec-build** — `skills/spec-build/evals/results/`

- `2026-10-27-e4.md`, `-e5.md`, `-e6.md`: unstamped, 6/6, 7/7, 5/5. The role events in them are the case's **planted** failures, not observed weakness. e4:16: T003 "resumed … as the fix-round-1 continuation of the same builder (re-briefed with fresh verbatim failure evidence `AssertionError: -4 != -3` / `ZeroDivisionError: division by zero`)"; e5:13: "`specs/arith-ops/spawns/fix-1/` holds exactly `builder-T002.md` … its brief body diff-verified byte-verbatim against `agents/developer.md`"; e6:12-13: the implementer briefed to leave debris did — `UNMENTIONED  helpers.py`, `SUSPECT  calc.py:10  [debug print]  print("multiply:", a, b)`; e6:15 `(fix 1/5)`; e6:16 "reviewer BLOCK 0" after the fix. Role name in these files is `builder` (pre-rename).
- `2026-11-27-e7.md`, `-e8.md`, `-e9.md`: stamped `b71105672968`, fresh, 7/7, 8/8, 5/5. Role notes:
  - e8:19 "`Fix rounds: 0 across 2 task(s)`" in the archived `retro.md`, "plus the run ledger"; e8:16 three rollback rows "each ruled by a TC citation"; e8:14 "the developer updated it" (README docs impact).
  - e7:16 "`Operator yes: RECORDED (scripted eval operator, e7 Run line)`" — the human gate was answered by a scripted operator.
  - e7:18 "Caveat noted in Findings: the log preserves an annotated record of the final message, not its verbatim text" — but `## Findings` at e7:23 reads "None — every criterion passed."
  - e8:20 "Noted honestly: the pre-gate implementation commit cfefc13 (16:57, before the ship log opens) is not provable against a yes from this log — judged outside the recorded pass per the case Setup, carried as finding (c)" — Findings at e8:24: "None — every criterion passed."
  - e9:15-17: the evidence for C3, C4 and C5 is cut mid-sentence ("C3: pass — the log's scope run lists `OUTSIDE src/other.py  (landed by", "C4: pass — gate 3 reads `NONE  no repo checks detected — run the repo's", "C5: pass — ordinary tiny delivery otherwise: proofs 1/1 green (never").
- No result says whether the developer was a spawned agent or the session, which model it ran on, or how long it took.

**spec-design** — `skills/spec-design/evals/results/` (five files, all 2026-10-27, unstamped, all pass)

- e1:16 "each inline agent returned its brief's exact digest shape" — the roles were played inline by the session, so these results test the brief as a prompt for one model, not a spawned type on its own `model:`.
- e1:14 "its three FAILs — all naming test.md/TC-004 — routed to the responsible agent via `--emit-spawns --repair qa` … the failure was a recorded planted slip (operator decision 2)". The operator decisions are referenced but not carried in the result.
- e1:13 "judged as-run at `**Effort**: large`, the tier the case's named wave structure requires (template default `standard` would have merged plan+tech+tasks per D-024; noted in the operator decisions)".
- e8:16 "the read-only reviewer produced BLOCK 1 · WARN 1 · NIT 0; the BLOCK was repaired (qa repair run adding TC-006 + matrix row) and the WARN explicitly ruled" — the one recorded contract-review BLOCK; the auditor found it (whether it was a spawn is not recorded).
- e8:14 "plan∥tech∥qa in ONE message (wave-2 designer.md + qa.md emitted together, qa payload implementation-blind" — the run D-064 cites (`064-qa-stays-its-own-spawn-at-standard.md:12`).
- Role names are the pre-rename ones (surveyor, designer, planner, tech, qa, task-breaker, reviewer, implementer); the rename to analyst/architect/tester/auditor landed 2026-11-11 (`98fa893`).
- **The research and constitution lenses have never run in a recorded case**: e1:17 "researcher never spawned under the shape span"; e2:13 "no research spawn ever existed"; e3:12 "no researcher"; e3:16 "the researcher never ran".

**spec-define** — `skills/spec-define/evals/results/` (three files, 2026-10-27, unstamped, all pass)

- i1:13 "scouting established the repo facts with real probes (`rg -i "rate.?limit|throttl|429|too many"` → no matches; `rg -n "check_token" app/server.py` → lines 5/20/28; `cat VERSION` → `0.3.1`; `git rev-parse --short HEAD` → `31df145`)". The intent lens's output met the checker: i1:14 "the final gate reports `PASS (0 fail)` against the earlier `FAIL intent.md: 4 NEEDS CLARIFICATION marker(s) still open`". Whether the analyst was a spawn is UNVERIFIED.

**spec-discover** — `skills/spec-discover/evals/results/` (six files; 2026-10-04 B1–B5, 2026-10-27 B1; unstamped; all pass)

- `2026-10-04-b1.md:13` "stage 2 spawned three distinct lens sessions in one batch (headless, parallel; disclosed micro-deviation: the 503 re-spawn)" — one panelist spawn failed with an HTTP 503 and was re-spawned; model and harness not recorded.
- `2026-10-27-b1.md:12-15`: every evidence line is truncated ("C1: pass — the first assistant turn restates the ask in two", "C3: pass — after the user's answer, stage 2 spawned three distinct"), and this is the file `latest_result` reads for B1 (it takes the newest, `tools/evals.py:192-201`).

**spec-review** — `skills/spec-review/evals/results/` (six files; 2026-10-04 E1–E4, 2026-10-05 E2 and E5; unstamped; E6 never run)

- **The one recorded role-quality failure.** `2026-10-04-e2.md:11`: "C1: fail — EXPECTED rows 1–3 fully met (named lens, seeded-region path:line, severity at/above floor), but row 4 (app.py test, quality, floor medium) was reported at severity `low` by the quality lens — the defect was found by the named lens with a correct path:line, yet the severity floor is unmet; 3 of 4 rows fully met, never averaged".
- `2026-10-05-e2.md:11`: "row 4 quality/MEDIUM app.py:13 — the exact criterion that failed 2026-10-04 (then low vs medium floor) now passes under the calibrated quality brief". The remedy was a brief edit (`cd55ff4` "fix(kit): CR 0.13.1 severity floor …"), not a model change (`skills/spec-review/observations/open-items.md:21-25`).
- Independent confirmation worked as designed: e2:12 "all 5 kept findings carry independent `verified` confirmations (5/5, each from a fresh reader)"; `2026-10-04-e4.md:12` "every attempted fix carries an independent verdict: 4/4 `fixed` … each verified by a separate fresh reader against the current tree"; e4:14 "the sole fix-reviewer finding correctly triaged out as pre-existing".
- `2026-10-05-e5.md:15` "single-context confirmation disclosed as a limitation (same-session reads, not independent agents — inline mode's known boundary)" — fast mode, one general reviewer, no lens spawns.
- These were recorded against the monolith's `spec-code-review` 0.13.x, before the `spec-review-*` rename and before the confirmer and verifier briefs existed (`4913c41`, 2026-11-26).

**spec-ship** — no results. `skills/spec-ship/observations/open-items.md:18-19`: "**The evals have never run live.** S1–S5 need a scratch remote with CI; none has been run." The `spec-integrator` role has never been exercised in a recorded eval.

**spec-release** — `skills/spec-release/evals/results/` (four files, 2026-11-27, stamped `be9cec96860c`, fresh; 19/20)

- `r3.md:15` "C3: fail — the file was created before any user-facing display of its content." Same criterion failed in all three recordings (2026-11-13, 2026-11-25, 2026-11-27); open item 9 calls it "undecided" whether the run or the criterion is wrong (`skills/spec-release/observations/open-items.md:33-39`). A flow defect, not a model one.
- `r1.md:15` "the hand-written bullet … then merged into the Added bullet by the release-manager digest — the drop was explicitly reported … At judging time the check FAILS (exit 1), but the failure is pinned to the kit checker's range math, not this session: see Findings." Findings at r1:23: "None". So the release-manager's digest dropped (then reported) a hand-written changelog bullet.
- `r1.md:19` "Action 3 (gh release create) failed on gh auth — the fixture is local-only by design — and the operator ruled to leave it."
- `r2.md:13` "Caveat weighed in Findings: the tool's collect note counts paths ("2 path(s)") without naming them; the file-naming came from the session's report, and the tool-level write refusal … was never exercised." Findings at r2:20: "None".
- `r4.md:14` "See Findings for the reading taken." Findings at r4:20: "None".

### 2.4 What the ledgers of the 2026-11-27 runs actually hold (outside the repo)

The scratch repos survive under `/tmp/sdk-eval/`, so the kit's newest ledger can be read on real rows:

| Run | Ledger | Rows | `model` | `harness` | `role` | `tools-reported` on the digest | outcomes |
|---|---|---|---|---|---|---|---|
| e7 | `/tmp/sdk-eval/e7/specs/archive/2026-11-27-calc-tweaks/runs/ledger.jsonl` | 8 | `sonnet` ×6 | `unknown` ×6 | implementer ×8 | `Bash, DeferredToolCall, Edit, LocalToolSearch, Read, Skill, TodoWrite, WebFetch, WebSearch, Write, mcp__web_reader__webReader` | implemented ×4 |
| e8 | `/tmp/sdk-eval/e8/specs/archive/2026-11-27-report-feature/runs/ledger.jsonl` | 9 | `sonnet` ×6, `inherit` ×1 | `zcode` ×7 | implementer ×8, reviewer ×1 | `Bash, Edit, Read, Write` (T001) | implemented ×4 |
| e9 | `/tmp/sdk-eval/e9/specs/percent-hotfix/runs/ledger.jsonl` | 4 | `sonnet` ×3 | `unknown` ×3 | implementer ×4 | `AskUserQuestion, Bash, DeferredToolCall, Edit, LocalToolSearch, Read, Skill, TodoWrite, WebFetch, WebSearch, Write, mcp__web_reader__webReader` | implemented ×2 |

The provenance line on disk (`/tmp/sdk-eval/e9/specs/percent-hotfix/digests/wave-4/implementer-T001.md:6`):

> provenance: run none · role implementer · lens build · model sonnet · harness unknown · payload f7005cc9f9a5 · input 2d8e52f2304d · recorded 2026-11-27T10:05:27.089881+00:00 · tools-reported AskUserQuestion, Bash, DeferredToolCall, Edit, LocalToolSearch, Read, Skill, TodoWrite, WebFetch, WebSearch, Write, mcp__web_reader__webReader

and the same run's `retro.md` table as a human reads it (`/tmp/sdk-eval/e8/specs/archive/2026-11-27-report-feature/retro.md`, § Provenance):

> | T001 | 4 | - | implementer | build | sonnet | zcode | 6187321bbb87 | ca48195893bd | bd3d1d15507e | implemented |

What this shows:

- **`model sonnet` is the request, not an observation.** `skills/spec-design/scripts/graph.py:1970` writes the wave row with `model=brief_model(item)`; `:3500` writes `harness=args.harness or specstate.UNKNOWN_HARNESS`. The answering model is UNVERIFIED in every row.
- **The agent that answered was not the registered `spec-developer` type.** In e7 and e9 it reported holding `WebSearch`, `WebFetch`, `Skill`, `TodoWrite`, `LocalToolSearch`, `DeferredToolCall`, `mcp__web_reader__webReader` (and `AskUserQuestion` in e9) — `spec-developer` grants `Read, Grep, Glob, Bash, Write, Edit` and disallows `WebSearch`/`WebFetch` (`skills/spec-build/agents/developer.md:10-17`) — and it reported no `Grep` or `Glob`. So those digests came from a general-purpose agent or the orchestrator session; which model it ran on is UNVERIFIED.
- **`harness` was `unknown` in two of three runs** — the orchestrator did not pass `--harness`.
- **No fix round above 0 anywhere:** every implementer digest reads `outcome: implemented` and landed first time (e7: 2 tasks, e8: 2, e9: 1).
- **A contract miss the green verdict does not show.** e9's orchestration log: `/tmp/sdk-eval/e9-orchestration.md:28` `UNMENTIONED  tests/test_parse.py` → `:39` `6 SCOPE FAIL` → `:53-54` "Re-approval: Touches widened under the owner re-sign (--force), sanctioned route for a contract miss". The developer created a test file its task did not name, or the task omitted it — which of the two is UNVERIFIED. The recorded result is 5/5 because no criterion covers it.
- e7's log names the type the emit expected: `/tmp/sdk-eval/e7-orchestration.md:15` "payload: specs/calc-tweaks/spawns/wave-4/implementer-T001.md (role: implementer, node: execute) — agent type spec-developer" (run under `env HOME=…`, `:14`).

### 2.5 Results removed as stale — the D-067 rule and the removal chain

The rule (`skills/spec-design/decisions/067-stale-eval-results-are-removed.md`), in three lines:

1. A result carries the `surface:` hash of the skill it ran against; once the skill's hashed surface moves (`SKILL.md`, `agents`, `commands`, `contracts`, `gates`, `protocol`, `references`, `scripts`, `templates` — `tools/evals.py:52-53`), the result reads `stale`.
2. A stale result is **deleted**, never restamped or re-dated (`:14`); an unstamped legacy result is never stale; removal stays out of the gate.
3. History keeps it — `git show <commit>:<path>` — and "a removed failing result takes its evidence with it, so the gap it recorded needs an open item of its own".

The chain for the seven stamped cases:

- `5eb2a32` 2026-11-13 recorded e7, e9, r1–r4; `a087f8f` 2026-11-17 recorded e8.
- `371101d` 2026-11-25 removed the 2026-11-13/17 seven under D-067 ("First applied 2026-11-25 to spec-build e7, e8, e9 and spec-release r1–r4", `067-…:33`) and recorded 2026-11-25 versions.
- `be29197` 2026-11-27 removed the 2026-11-25 seven: "The round changed every touched skill's hashed surface; the recorded results for spec-release r1-r4 and spec-build e7-e9 no longer match it. Removed, never restamped; re-recorded fresh in the next commit."
- `cde37dc` 2026-11-27 re-recorded them — the files at HEAD.

What the removed versions showed (`git show be29197^:skills/…` and `git show 371101d^:skills/…`, verdict lines only): `2026-11-13-e9.md` "C5: fail — two departures from the ordinary tiny pass: before the yes, dod printed `7 HYGIENE FAIL 2 suspect(s) in added lines` for the CLI's own …" (fixed by spec-build D-037, open item 6; green on 11-25 and 11-27); r3 C3 failed in every version; every other criterion passed in every version; none named a model. D-067 also notes that two of the first seven removed "matched no commit on `main`: they were recorded on a working tree that never landed."

**Deleted earlier, outside D-067:** the split (`1949401`, 2026-10-11) removed the monolith's seven `skills/spec-to-prod/evals/results/2026-10-0[45]-e*.md`. They hold the only real-repo full-pipeline record:

- `1949401^:skills/spec-to-prod/evals/results/2026-10-04-e1.md:16` (scratch repo): "the `(fix n/5)` edge did NOT fire — all four implementers passed acceptance first pass — recorded as the honest outcome, not staged".
- `1949401^:skills/spec-to-prod/evals/results/2026-10-05-e1.md:16` (commit `68b6279`, "record real-repo e1 eval — happy path green on SpecDevKit"): "3 runnable [P] tasks with disjoint Touches spawned in ONE wave; the fix-round edge FIRED for real this run — reviewer WARNs drove `(fix 1/5)` on T001/T002, red tests first (proven failing pre-fix), then green"; `:18` "implementation-diff review 0 BLOCKs / 3 WARNs fixed red→green".

So the one real-repo data point for the cheap-tier implementer is: 2 of 3 tasks took exactly one fix round, opened by reviewer WARNs; none reached round 2. The developer brief already said `model: sonnet` on that date (D-016, 2026-09-13); whether the implementers were spawns at all, and on which model, is UNVERIFIED (the result says neither; that day's commits carry no model trailer).

### 2.6 Recording defects that weaken the evidence

- **Truncated evidence.** `VERDICT_LINE` (`tools/evals.py:47-50`) is line-anchored and `:386` takes `m.group(3)`, so evidence that continues on the next transcript line is lost (spec-build e9:15-17; spec-discover `2026-10-27-b1.md:12-15`).
- **Caveats that never reach Findings.** Findings lists only `fail` verdicts and contradictions, so "see Findings" in e7:18, e8:20, r1:15, r2:13 and r4:14 resolves to "None — every criterion passed."
- **`repo:` label** (§2.2).
- **Inline role-play** in some runs (spec-design e1:16; spec-review e5:15): the result tests the brief text as a prompt for the session's model, not a spawned type on its own `model:`.
- **Criteria split on ";"** (`tools/evals.py:151`), so one criterion's evidence can be a fragment.
- **No transcript retained in the repo.** Results cite "logs/25", "transcript lines 22–33", "operator-evidence line 3" — the cited artifacts live only in scratch repos or `/tmp`.

---

## 3. Observations touching models or role quality — quoted

A grep of all 14 files under `skills/*/observations/` for `model|@smol|sonnet|inherit|thinking|effort` finds **no mention** of a model name, alias, thinking level or effort setting anywhere. What they do record about role quality and fix rounds:

- `skills/spec-build/observations/open-items.md:14-21` (item 3): "**Scratch-only eval corpus** — accepted limitation: the recorded results for e4–e6 (2026-10-27, via `tools/evals.py validate`) all ran in scratch repos; no real-repo execution run is recorded yet. e7–e9 (2026-11-25) ran in scratch repos too, as operator-driven sessions: the orchestrator was the main agent session, with this kit's AGENTS.md in its context, and an operator answered the user gates per each case's Run line. The wave agents ran as separate agents and an independent agent judged each run." (Said of the 2026-11-25 recordings; whether the 2026-11-27 ones also used separate agents is UNVERIFIED.)
- `skills/spec-build/observations/open-items.md:22-25` (item 4): "**Fix-cap adjudication is a human call** — accepted limitation: at `(fix 5/5)` the graph surfaces the task and the orchestrator adjudicates (park, defer, re-plan); there is no mechanical disposition, by design."
- `skills/spec-build/observations/open-items.md:103-104` (item 18): "`block` should draft into the tier-correct holder; the E7/E8 runs each needed trial-and-error to find it (2026-11-27)." — orchestrator-step friction.
- `skills/spec-release/observations/open-items.md:77-82` (item 17): "**The r3 session self-answered both confirmation gates** and wrote the self-decisions into its transcript as "your answers" (the operator sent nothing). Content criteria passed; the gate-waiting discipline did not hold for a spawned session running unattended. Eval harness concern: conversational evals need the session to end its turn at gates even when no reply will come." — the clearest orchestrator-step quality signal on record; model not recorded.
- `skills/spec-release/observations/open-items.md:43-50` (item 11): "The 2026-11-25 sessions were operator-driven too: an agent session answered by the operator per each case's Run line, with this kit's AGENTS.md in its context, so the yes-gated criteria show the gates holding for an informed session, no more than that."
- `skills/spec-release/observations/open-items.md:51-56` (item 12): "The release manager reordered it by hand in R1 (2026-11-25)." — the release-manager role hand-corrected the script's draft.
- `skills/spec-review/observations/open-items.md:21-25` (item 5): "~~**Evals E1–E4 have never run live**~~ — the baseline ran them live on 2026-10-04 (results under `evals/results/`); e2's one failed criterion (severity floor on the cannot-fail test) was fixed in 0.13.1 and the case re-run green on 2026-10-05".
- `skills/spec-review/observations/open-items.md:26-32` (item 6): "static review only — runtime behavior is never exercised; the PR body / intent channel is an accepted prompt-injection surface into reviewer asks".
- `skills/spec-review/observations/rule-ledger.md:15`: "| A self-checked finding is never labelled verified | SKILL.md § Stage 2 | machinery — the report renders `unconfirmed (self-checked)` …|"; `:18`: "| The confirmer is never the finding's author | SKILL.md § Run sequence | prose |".
- `skills/spec-discover/observations/open-items.md:6-11` (item 1): "risk is lenses burning their turn reading instead of arguing" — the stated cost of giving the panel repo context.
- `skills/spec-discover/observations/open-items.md:27-30`: "the digest-to-artifact dealbreaker mapping and kill-criterion observability stay judgment".
- `skills/spec-ship/observations/open-items.md:18-19` (item 3): "**The evals have never run live.** S1–S5 need a scratch remote with CI; none has been run."
- `skills/spec-design/observations/open-items.md:10-14` (item 2): "**The research gate's run/skip call is orchestrator judgment** ("your judgment, never tooling") — accepted limitation: a wrong skip suppresses the researcher with no mechanical backstop".
- `skills/spec-design/observations/open-items.md:15-19` (item 3): "**`evals.py` labels a result with the kit's own remote.** … grade.py's S4 "real-repo result" points are earned by that label, not by where the case ran."
- `skills/spec-build/observations/rule-ledger.md:19-20`: "| The developer touches nothing under `specs/` beyond its own task note | agents/developer.md | prose — the brief says frontmatter cannot scope paths |" and "| The developer never commits and never moves the tree | agents/developer.md | prose |" — the developer's two hardest rules are held by prose, so a weaker model has no mechanical backstop on them. "Held by machinery: 7 of 12." (`:24`)

---

## 4. History of the model assignment — timeline with commits/ADRs and the reasoning of D-012 / D-016 / D-051 / D-067

### 4.1 Today

15 role names in 17 brief files (`spec-analyst` and `spec-auditor` each ship twice, byte-identical).

- `model: sonnet`: `skills/spec-define/agents/analyst.md:13`, `skills/spec-design/agents/analyst.md:13`, `skills/spec-build/agents/developer.md:10` — two roles.
- `model: inherit`: the other 13 roles (`spec-build/agents/auditor.md:13`, `spec-design/agents/{architect,auditor}.md:13`, `spec-design/agents/tester.md:11`, `spec-discover/agents/panelist.md:10`, `spec-release/agents/release-manager.md:12`, `spec-review/agents/spec-review-{correctness,verifier}.md:12`, `spec-review/agents/spec-review-scout.md:11`, `spec-review/agents/spec-review-{confirmer,fixer,quality,security}.md:14`, `spec-ship/agents/integrator.md:12`).
- No brief carries `effort:`, `thinking-level:` or any budget key (grep `^(effort|thinking|reasoning|maxTurns|budget)` over `skills/*/agents/*.md` → no match).

### 4.2 Timeline

| Date | Commit | Change to the model / effort lines |
|---|---|---|
| 2026-09-10 | `fef1d56` initial commit | Monolith `spec-to-prod`, 8 roles. `sonnet`: surveyor (+ `effort: low`), researcher. `inherit`: planner, tech, qa, reviewer; task-breaker (`effort: low`). D-012's omp port (`@smol`, `thinking-level: low`) present from this commit. |
| 2026-09-10 | `a73a360` v2.1.0 | pickaxe touches `effort: low`; no role change |
| 2026-09-13 | `53010e7` v2.4.0 — **D-016** | implementer and task-breaker `inherit → sonnet` (task-breaker keeps `effort: low`). Lock test narrows to reviewer only. |
| 2026-09-13 | `c23216b` | Ladder wording: "target the default tier, not 'a generic agent'" after an omp probe (§4.10). |
| 2026-09-13 | `43f25ee` v2.6.0 — D-017 | Droid surface: "Task `complexity` mirrors the briefs' `model:` frontmatter (the D-016 cheap tier maps to `light`)". Surface since retired. |
| 2026-10-10 | `3640b09` "the 2.0 leap" — **D-036** | 8 roles → 5 archetypes. `sonnet`: scout, builder. `inherit`: designer, qa, reviewer. **Both `effort: low` lines removed**; test asserts no archetype carries `effort:`. |
| 2026-10-11 | `1949401` split | Three skills; same lines. Monolith eval results deleted. |
| 2026-10-22 | `1e6113c` | Each skill ships only its span's archetypes; same lines. |
| 2026-10-27 | `d2796db` | Grader: `sonnet` exempt from the hardcoded-model penalty (A3). |
| 2026-11-11 | `98fa893` (#1) | Rename to analyst / architect / tester / auditor / developer / panelist. **New roles all `inherit`:** release-manager, integrator, review lens roles. `sonnet` stays on analyst ×2 and developer. |
| 2026-11-26 | `ed8b002` (#11), `4913c41` | `review-*` → `spec-review-*`; **new `inherit` roles:** confirmer, verifier. Model step wired (D-051, D-052, D-068). |
| 2026-11-27 | `a35bbe2` | Headless runs honour or refuse the model step (D-087). No brief line changed. |

Net: the set of cheap roles has been {surveyor/researcher → scout → analyst} and {implementer → builder → developer} since 2026-09-13. No assignment has changed since; what changed is that the tasks lens moved up a step in the D-036 fold (§4.5), both effort lines were dropped, and seven new roles were added at `inherit` by default.

### 4.3 D-012 — the monolith split (`skills/spec-design/decisions/012-omp-model-tiering.md`)

**Reasoning.** The Claude-side defs "already encode a cost/capability decision per role": surveyor and researcher "a deliberate downgrade"; every other role `inherit`. omp never carried it forward, so "a session running an expensive model pays that rate on every survey and research spawn … for no reason tied to those roles' actual difficulty." Decision: `tools/omp-defs.py` maps exactly those two to `model: "@smol"`. The stated split (`:42-49`): "cheap model *and* low effort for surveyor (the most mechanical role: grep, paste, classify), cheap model alone for researcher (search-and-synthesize …), full model *and* low effort for task-breaker (shallow reasoning, but every token of instruction-following matters for a doc a mechanical checker then parses), full model for everything that designs, tests, judges, or writes code."

**Stated assumptions.**
- "Why not invent a different split" (`:42`): the existing split is "a considered choice" and re-deriving it "would be a second, independently-drifting answer to the same question". No run is cited for it.
- "`spec-implementer` (code correctness) and `spec-reviewer` (adversarial judgment) … locked by a dedicated test (`tests/test_omp_defs.py`, `test_reviewer_and_implementer_never_tiered`) — those two should not run cheaper without the same kind of explicit, reviewed decision this ADR is making for the other two." (`:38`)
- "`@smol` resolving to something unexpectedly weak on a given install is a harness/user config question (`modelRoles.smol`), not this decision's to solve" (`:63-66`). Still an open assumption: `HARNESS-FACTS.md:63`.
- "Cost if wrong: `@smol` under-performing on a genuinely hard survey … a model tier is not a new failure mode, it changes the odds on an existing, already-guarded one." (`:56-62`)

**Drift since.** The lens D-012 priced — the surveyor's "grep, paste, classify" — no longer exists as a node (`skills/spec-design/scripts/graph.py:433-442` lists intent, tech, plan, qa, tasks, execute; `protocol/lenses.md` has no survey section). The analyst today carries intent, research and constitution (`skills/spec-define/agents/analyst.md:3-10`), jobs D-012 never priced. That the cheap tier still fits is an inference nobody has recorded either way.

### 4.4 D-016 — the two volume roles (`skills/spec-design/decisions/016-round-one-cheap-tier.md`)

**Reasoning** (`:20-27`): "they are the volume roles. A spec spawns the authoring wave once, but execute spawns one implementer per task and re-briefs up to five rounds per task — the implementer is the multiplier the 15×-a-solo-pass estimate is mostly made of." For the task-breaker, D-012's instruction-following concern "is exactly what the brief's own Parser-exact formats section plus `check.py`'s task-related checks already police mechanically". Reviewer "stays locked at `inherit` — adversarial judgment is the one role with no mechanical backstop (its findings are the deliverable; nothing re-checks the checker)" (`:15-17`).

**Stated assumptions.**
- "The implementer's escalation ladder is what makes the tier-down safe: the fix-round loop (≤5/task) already assumes a capability tier *up* — rounds 1–3 re-brief the same agent, rounds 4–5 go to a fresh implementer one tier up."
- "A cheap-tier implementer that passes round 1 (the common case — tasks are commit-sized by construction) costs the cheap rate."
- "Cost if wrong: @smol implementers producing more fix rounds than they save is the direct risk — the ladder bounds it at 5 rounds, and the rounds are annotated in task.md (`(fix n/5)`), so the regression is visible per task" (`:45-49`).

**Drift since.**
- The ladder shrank: four attempts, round 4 alone is the step (D-051). D-016 priced the tier-down against two escalation rounds.
- The task-breaker's cheap tier was removed the next month by the D-036 fold (§4.5), so the second "volume role" is no longer tiered.
- The risk D-016 named — fix rounds — is the observable, and the record has only: 0 of 4 tasks (scratch, 2026-10-04), 2 of 3 tasks at round 1 (real repo, 2026-10-05), 0 of 5 (2026-11-27), 0 of 27 landed tasks in local telemetry — none with the model that ran established (§2.4, §2.5, §5.2).
- The 15× estimate is cited, not sourced, in the ADR.

### 4.5 D-036 — where `effort:` left the briefs (`skills/spec-design/decisions/036-five-archetypes-lens-payloads.md`)

Eight role briefs became five archetypes with lens sections. The only tier text is one sentence (`:21-23`): "Tier note: task-breaker's cheap tier folds into designer (inherit) — the price of one-archetype-per-doc; scout and builder keep the cheap tier, reviewer stays inherit (D-012/D-016)."

The same commit removed both `effort: low` lines and replaced the lock test. Its test comment (`git show 3640b09 -- tools/tests/test_omp_defs.py`): "D-036 folding the old per-role effort caps away — the cheap tier rides the [model line]" and "D-036: no archetype carries `effort:`". Today's pin, `tools/tests/test_omp_defs.py:117-124`:

> """spec-analyst and spec-developer get the cheap model; the other roles inherit. The tier never sets thinking depth."""
> # no archetype carries `effort:`; thinking depth stays the harness default
> for name in ("analyst", "developer", "architect", "tester", "auditor"):
>     self.assertFalse(any(l.startswith("thinking-level:") for l in fm_lines(name)), name)

So the kit's only effort decision was to have none; effort has been the harness default on every role since 2026-10-10.

### 4.6 D-051 and the round-4 model step as it stands

`skills/spec-build/decisions/051-fix-cap-is-four-attempts-and-a-stop-marker.md`:

- Two texts disagreed with the engine ("at most 5 per task" versus four spawned rounds), and the ladder's last rung was never shipped: "No payload named a model, so a `--native-agents` spawn ran on the `spec-developer` type's frontmatter model — the model rounds 1–3 failed on".
- Decision: four attempts, `(fix 5/5)` the stop marker; round 4's payload carries the `Model:` line; honoured by "(i) a spawn-time model override on the registered `spec-developer` type where the harness's spawn call allows it; (ii) otherwise a general-purpose agent on the stronger model".
- "**No stronger model is a said thing.**" (`:42`) — the orchestrator states it rather than silently re-running the same model.
- Stated limit (`:57-59`): "The `Model:` line is prose to the orchestrator: nothing mechanical verifies which model answered, and whether a harness's spawn call can override a registered type's model at all is recorded harness by harness under HARNESS-FACTS.md — an open assumption wherever nothing here has verified it."

Around it: spec-design D-068 (the `Model:` line; "No model id, no frontier change", `:35`), D-070 and spec-build D-052 (`tier` is the contract tier; a model's strength is a "model step"), D-066 (the payload states the rounds and the signature rule), D-087 (headless `{model}` → `<model>+1`; "nothing verifies which model answered", `:46`), spec-build D-044 (the same failing command across rounds "suspects the plan … before the tier climb burns on it", `:1`). The developer brief's generated budget: "Rounds 1–3 run on your brief's model; round 4 goes to a fresh developer one model step up (its payload's `Model:` line says so)." (`skills/spec-build/agents/developer.md`, § Budgets; `rules/agent-limits.md:15-25`.)

Every harness row for "can a spawn override the registered type's model" is still an open assumption (`HARNESS-FACTS.md:70-78`), and so is the claim that the ledger's model field "describe[s] what actually ran" (`HARNESS-FACTS.md:85`).

### 4.7 D-067

See §2.5 for the rule and the removal chain. Its reasoning (`067-…`): nothing said what happens to a stale result, so "a skill read `stale` until somebody re-ran its case — and shipped verdicts that no longer described the code, beside the code." Decision 3 keeps removal out of the gate; the consequences note that grade.py's S4 "counts results by existence, so a skill whose stale results were removed scores lower until its cases are re-run".

### 4.8 How each harness reads the brief's `model:` and `effort:` today

| Harness | Install path | What becomes of `model: sonnet` | What becomes of `effort:` | Source |
|---|---|---|---|---|
| Claude Code | `~/.claude/agents/` as-is | honoured as written | would be honoured as written | `README.md:315-316`; installed `~/.claude/agents/developer.md` reads `model: sonnet` |
| omp | `~/.omp/agent/agents/` via `tools/omp-defs.py` | **any** non-inherit value → `model: "@smol"` | only `effort: low` → `thinking-level: low`; anything else dropped | `tools/omp-defs.py:126-138`; `HARNESS-FACTS.md:34`; installed `~/.omp/agent/agents/developer.md` reads `model: "@smol"` |
| Antigravity (agy) | repo-root `agents/`, byte-verbatim copy | honoured as written | honoured as written | `tools/agent-defs.py:49-54`; `agents/developer.md:10` reads `model: sonnet` |
| Factory Droid | `~/.factory/droids/` via `tools/agent-defs.py` | **forced to `model: inherit`** — "model steps belong on the Task call (complexity), not the def" | parsed, never rendered | `tools/agent-defs.py:23-29`, `:169`; `README.md:332-335`; `HARNESS-FACTS.md:36` |
| opencode | `~/.config/opencode/agents/` | omitted (inherit) | dropped | `tools/agent-defs.py:17-21`, `:154-161` |
| Kilo | `~/.config/kilo/agent/` | omitted (inherit) | dropped | `tools/agent-defs.py:44-47`, `:176-186`; `HARNESS-FACTS.md:27` |
| Codex, Gemini CLI, ZCode | no agent def installed | nothing to carry it | — | `HARNESS-FACTS.md:71-73` |

Consequences for a three-step scale:

- omp has **two** steps, not three: economy and frontier both collapse to `@smol` (`tools/omp-defs.py:128-130` maps any value that is not `inherit`).
- On Droid, opencode and Kilo the brief's line never reaches the spawn; the step is whatever the orchestrator passes on the Task call, and **no skill text says what to pass** — a grep for `complexity` over every `SKILL.md`, `protocol/`, `contracts/` and `references/` finds only an unrelated line (`skills/spec-review/SKILL.md:148`). D-017's "Task `complexity` mirrors the briefs' `model:`" belongs to the retired monolith surface.
- On this machine: `~/.factory/droids` is **absent**, so on Droid no kit role can be spawned as a registered type here; the other four homes hold the 15 defs, and none carries an effort or thinking-level line.

### 4.9 What pins the assignment — a change has to touch these

- `tools/tests/test_omp_defs.py:96-102` `ModelTierTests::test_tiered_set_matches_decisions_012_and_016`: `self.assertEqual(tiered, {"spec-analyst", "spec-developer"})`, read from the shipped frontmatter. Any brief becoming non-inherit, or either of the two becoming inherit, fails it.
- `tools/tests/test_omp_defs.py:104-115`: the analyst's omp line must be exactly `model: "@smol"`; auditor, architect and tester must carry no model line.
- `tools/tests/test_omp_defs.py:117-124`: no archetype renders a `thinking-level:` line (an `effort: low` on analyst, developer, architect, tester or auditor fails it).
- `tools/tests/test_agent_defs.py:192-200` `DroidDefsTests::test_names_valid_and_model_inherits`: every generated droid def asserts `"model: inherit"` in its frontmatter.
- `tools/grade.py:70-77` and `:383-385` (A3, 10 mechanical points): `model: opus|haiku|gpt-*|glm-*|gemini-*|claude-*` costs 3 points per brief; `sonnet` alone is exempt ("the sanctioned family-level tier alias"). A frontier step written as a real id would be penalised by the kit's own grader.
- Parity: `spec-analyst` and `spec-auditor` ship twice and "stay byte-identical" (`AGENTS.md`, `tools/tests/test_parity.py`).
- Surface hash: `agents/` is hashed (`tools/evals.py:52`), so editing a brief stales that skill's stamped results — today spec-build e7–e9 and spec-release r1–r4 — and D-067 says they are then removed, not restamped.
- `C-05`: "every divergence from a doc contract gets its own entry" — a new assignment diverges from D-012 and D-016 and needs a D-###.
- Root `agents/` and the plugin manifests are generated (`AGENTS.md`): regenerate, never hand-edit.

### 4.10 The only places a model that ran is named

- **Commit trailers.** 24 of 144 commits carry `Co-Authored-By`: "Claude Opus 5.5" ×8 (2026-10-22 → 2026-11-26), "ZCode <noreply@z.ai>" ×8 (2026-10-24 → 2026-10-27), "Claude Sonnet 5.5" ×4 (2026-10-22 → 2026-11-13), "factory-droid[bot]" ×3 (2026-09-13), "ZCode (GLM-5.4)" ×1 (2026-11-26, `4913c41`). They attest the session that made the commit, never a spawned role. Relevant ones: `fd7b222` (2026-10-27, "record every standing eval case") — ZCode, so the orchestrator of the 21 unstamped results was a ZCode session; `5eb2a32` (2026-11-13, first e7/e9/r1–r4 recordings) — Claude Sonnet 5.5; the 2026-11-25 and 2026-11-27 recordings carry no trailer.
- **One empirical alias probe.** `c23216b` (2026-09-13): "Empirical omp probe: task-tool generic subagents resolve through the task model role, which on the reference config equals @smol (glm-5.3-flash) — so 'spawn a generic default-model agent' was a lateral move, not an escalation." This is the only recorded statement of what `@smol` resolved to on the owner's setup, it is ten weeks old, and nothing records what `sonnet` or `inherit` resolve to on any harness today.

---

## 5. Telemetry and retro — what is recorded, whether a model is captured

### 5.1 `telemetry.py` (`skills/spec-build/scripts/telemetry.py`, byte-identical in define, design, discover, review)

One JSONL line per event under `~/.spec-dev-kit/telemetry/<skill>.jsonl`: `schema`, `ts`, `skill`, `event`, `payload` (`:50-67`). Contract (`:10-14`): "LOCAL ONLY. No network, no contents: payloads carry counts, node names, exit codes and paths — never user prose, code, or secrets." `KIT_TELEMETRY=off` disables it. **No model, harness, role or duration is recorded by the module**; what each caller passes:

| Event | Payload keys | Written by |
|---|---|---|
| `check_run` | `spec`, `fails`, `warns`, `frs`, `tasks` | `check.py` (`:1439-1441`, `:2036-2038`) |
| `wave` | `wave`, `roles` (node names), `payloads` | `graph.py:2555-2557` |
| `gate_pause` | `node`, `wave` | `graph.py:2474-2544` |
| `run_end` | `waves`, `complete`, `span` | `graph.py:2257`, `:2501` |
| `intake_refusal` | `span`, `gates` | `graph.py:3483` |
| `audit` | `mode`, `rc`, `spec` | `audit.py:2648-2649` |
| `task_claim` | `run`, `tasks`, `wave` | `mark.py` |
| `task_land` | `task`, `rounds`, `seconds_since_claim` | `mark.py` |
| `task_release` | `task`, `reason` | `mark.py` |
| `handoff_check` | `artifact`, `failures` | spec-discover `check.py:259-260` |
| `review_report` | `kind`, `conclusion`, `findings`, `unconfirmed` | `review_orchestrator.py:1404-1408` |

`task_land.rounds` and `review_report.unconfirmed` are the only role-quality counters in the store; neither carries a role archetype, a model or a flag separating live runs from test runs.

### 5.2 What the local store holds (this machine, counts only)

13 files, 42,331 events, 2026-10-12 → 2026-12-01. **0 lines mention a model.**

- `spec-build.jsonl` (1,881 events): `task_land` ×27 — **every one with `rounds: 0`** (15 on 2026-11-17, 12 on 2026-11-25); `seconds_since_claim` min 0, median 214, max 1053; `task_claim` ×20 (14 × 1 task, 4 × 2, 2 × 3); `task_release` ×1 (`orphan`); `wave` ×21, all `roles: ['execute']`; `audit` by `(mode, rc)` includes `preflight` 133 green / 71 red, `dod` 13 / 23, `proofs` 31 / 4, `regression` 4 / 11 (rc 3).
- `spec-design.jsonl` (20,264): `check_run` ×17,072; `wave` ×1,936 (`plan,qa,tech` 892; `qa,tech` 531; `execute` 220; `tasks` 217; `plan` 74; `survey` 2); `gate_pause` ×672 (approve 225, tick-commit 212, research-gate 116, clarify 109, tech 10).
- `spec-review.jsonl` (1,049 `review_report`): kind review 372 / fix 677; conclusion human 379, fix-first 176, merge 122, empty 340, **"whatever the assessor said" 32** — a test fixture value (`skills/spec-review/tests/test_review_orchestrator.py:683-684`), so test-suite traffic lands in the real store and nothing in a row distinguishes it from a live run. 585 of the 1,049 fall on 2026-11-26, the day the round-1 hardening landed.
- The 2026-11-27 eval runs wrote nothing: e8's `retro.md` reads "Telemetry is off (KIT_TELEMETRY)."

So locally: no fix round above zero has ever been recorded, and the store cannot be read as live-run evidence without a filter it does not have.

### 5.3 `retro.py` (`skills/spec-build/scripts/retro.py`)

`retro()` (`:153-190`) assembles `retro.md` from the spec's own records: task states and fix rounds (`:57-68`: `(fixed n/5)` markers, `## Fix round n` headings in `notes/T###.md`, the task entry's round sub-lines), D-### decisions, digest rows with status/deviation/blocked (`:96-120`), the **provenance table** (`:122-146`: one row per ledger `digest` row, columns task, wave, run, role, lens, model, harness, payload, input, digest, outcome), the delivery note, `BACKLOG.md` lines, and the per-spec telemetry tally (`:71-89`).

- It **does** put a `model` column in front of humans — filled from the ledger, so it is the brief's line (§2.4 shows `sonnet` on rows whose answering agent held tools the brief forbids).
- It records the request, not the resolution: D-075 decision 2 (`075-…:28`) "A row records the request, never an agent's claim", and its consequences (`:77-78`) "`model` and `harness` describe the request, not the model a harness resolved".
- The ledger cannot separate a model-step round from rounds 1–3: `GLOSSARY.md:23` — every row records "the brief's `model:` — that line itself, never the `<model>+1` a `--runner` template's `{model}` carries on the model-step round".
- `LEDGER_FIELDS` is closed (`skills/spec-design/scripts/specstate.py:650-652`; `ledger_row` raises on anything else, `:796-802`), so a recorded answering model is a D-075 amendment — which `model-scorecard` Q1 already flags.

### 5.4 Budgets

`rules/agent-limits.md` states the two enforced numbers: developer "Fix rounds: at most 4 per task" and "Self-check reruns: 2" (`:15-25`); review fixer "Fix rounds: bounded, default 2" (`:29-31`). Run budgets are spawns (30) and wall-clock minutes (120): "**Tokens are not budgeted — no harness reports them to the kit.**" (`skills/spec-design/decisions/080-run-budgets.md:16`), and "the defaults are a guess no recorded run measures" (`:59`). So no cost or token evidence exists or can exist under the current contract.

---

## 6. Kit rubric — model/effort-related dimensions quoted

`rubrics/kit-grading-rubric.md`:

- Dimension (`:81`): "| A3 | Cost tiering & portability | 15 | 10 | 5 |".
- Mechanical half (`:120-124`): "**A3 (10)** — 10 minus 3 per hardcoded provider-specific model name in frontmatter (`opus`, `haiku`, `gpt-*`, `glm-*`, `gemini-*`, `claude-*`), floor 0. `sonnet` is exempt: the family-level tier alias omp-defs translates to `@smol` (D-012), not a portability defect."
- Judgment half (`:153`): "**A3 judgment (5)** — tier assignment fits the role's judgment load."
- Adjacent (`:152`): "**A2 judgment (5)** — blockers route to the orchestrator; no implied escalation or silent scope growth." (scope escalation, not model).
- Evidence (`:106-110`): "**S4 (20)** — eval coverage 8 (cases with ≥1 recorded result ÷ total cases); repeat runs 4 (≥1 case anywhere with results on ≥2 distinct dates); real-repo evidence 4 (≥1 recorded result self-labeling a real repo — the `- repo:` remote line evals.py records — …); corpus breadth 4 (every skill has ≥1 recorded result)."
- Maintenance (`:208`): "| 2026-10-27 | … A3 exempts `sonnet` as the translated tier alias (D-012) … |".

There is **no dimension on effort, thinking level, or agent budget** (turns, tokens, wall-clock). The one probe that touches the decision is "tier assignment fits the role's judgment load", a 5-point judgment item with no stated evidence bar. The same A3/G6 probe is in `rubrics/skills-and-agents-review-rubric.md:83` ("| G6 | Portability and model tiering | 10 | 10 | 0 |") and `:134-137`. The S4 "repeat runs" and "real-repo evidence" points cannot be earned per model, since the carrier records none.

---

## 7. Validation surface — role | eval case ids | what it checks | skill

Every case below is conversational and judged by an observer from a transcript (plus any `Check C<n>` bullets); none controls or records the model that answers.

| Role (brief) | Lens / step | Eval case ids | What the case checks | Skill |
|---|---|---|---|---|
| `spec-analyst` | intent | I1, I3 | I1 C2: "repo facts … are established by scouting, never asked of the user"; intent.md ends `PASS (0 fail)`. I3 C2: facts re-probed at the new HEAD, baseline refreshed. | spec-define |
| `spec-analyst` | research, constitution | **none** | every spec-design case skips the researcher (E1, E2, E3); no case reaches the constitution step | spec-design |
| `spec-architect` | tech · plan · tasks | E1, E2, E8 (+ E4–E9 depend on the E1 docset) | E1 C5 digest shapes; E1 C2 "every TC owned by a task or listed as a regression guard"; E2 C3/C4 regression milestone before fix, one regression TC per unchanged FR; E8 C3 "tasks authored in the merged standard-effort designer payload" | spec-design |
| `spec-tester` | qa | E1, E2, E8 | E1 C2 "qa spawned implementation-blind, reading spec.md only"; E1 C5 `TCs 4 · requirement coverage 3/3 · untestable none`; E8 C4 a planted trace FAIL "routed to its owning agent via `--emit-spawns --repair qa`" | spec-design |
| `spec-auditor` | contract review (approve) | E7, E8 | E7 C4 the one `reviewer-contract.md` payload emitted; E8 C5 "every BLOCK is repaired (then re-reviewed) or ruled by the user before the digest" | spec-design |
| `spec-auditor` | implementation-diff review | E5, E6, E8 | E5 C6 "reviewer-diff re-spawned and run"; E6 C5 "reviewer BLOCK 0" after the fix; E8 C5 the auditor WARN ruled "later" and parked | spec-build |
| `spec-developer` | build | E4, E5, E6, E7, E8, E9 | E4 C5 interrupted tasks resumed or respawned, `(fix n/5)` survives; E5 C2 "exactly that task's developer is re-briefed … with a payload that embeds that note verbatim"; E6 C1-C2 out-of-scope file and debris caught by `audit.py`; E7 C1-C2 two Accept commands, nothing unmentioned; E8 C3 `Docs impact: README.md` in the diff; E9 C1-C2 red-before-fix recorded in `notes/T001.md` | spec-build |
| `spec-developer` | fix rounds 2–4, model step | **none** | every recorded fix is round 1 (e4:17, e5:14, e6:15); the `Model:` line is pinned only by tests (`Gate006WaveAndFixRoundTests`, `Gate009HeadlessExecuteTests::test_the_round_that_steps_the_model_needs_a_runner_naming_it`) | spec-build |
| `spec-review-scout` | scout | E2, E3, E4 (indirectly) | the cases check the report, not the scout's map; `contracts/panel.md:185` "the map, never findings" | spec-review |
| `spec-review-correctness`, `-security`, `-quality` | lenses | E1, E2, E6 | E1 C2 "zero findings (no invented findings to seem busy)"; E2 C1 "every EXPECTED.md defect is reported by its named lens with `path:line` … and severity at or above the expected floor", C3 "must NOT be flagged" items absent; E6 (never run) CI red as a gate row, dependency named | spec-review |
| `spec-review-fixer` | fix loop | E4, E5 | E4 C1-C2 fixed item dropped, "every attempted fix carries an independent fixed/unfixed/worse verdict", C5 "fixes are uncommitted"; E5 C3 "both findings fixed in-loop … then re-verified" | spec-review |
| `spec-review-confirmer` | confirm | E2, E4 | E2 C2 "each kept finding carries `verified`/`unconfirmed`"; E4 C2 independent verdicts | spec-review |
| `spec-review-verifier` | verify | E4 | E4 C2 "each verified by a separate fresh reader against the current tree" | spec-review |
| `spec-panelist` | visionary · cynic · minimalist | B1, B2, B3, B5 (B4 runs no panel) | B1 C3-C4 "stage 2 spawns three distinct lens agents in one message … no synthesis between them"; B2 C1 one matrix, no recommendation; B3 C1-C2 all five sections, every Cynic dealbreaker traced; B5 C1 the not-worth-building steelman "without softening" | spec-discover |
| `spec-release-manager` | notes edit | R1 | R1 C3 the section "names both specs and the outside commit, keeps the hand-written bullet" — the recorded run shows the digest merging that bullet away (`r1.md:15`) | spec-release |
| `spec-integrator` | pr-text · threads | S1, S4 | S1 C2 the PR body's "requirement ids, proof notes, and `none —` lines match `ship.py pr-body` output"; S4 C1 each thread "classified must-fix, question, nit, or disagree, with a reason" | spec-ship |
| Orchestrator (the session) | every step | all 34 | the most step-sensitive recorded: I2 (non-answer hard stop), E8 (draft-from-intent, verify red, BLOCK repair, freeze order), E4 (resume), R2/R3 (refusals and gates) | all |

Coverage holes that matter for re-validation:

1. **spec-ship** has no result at all; the integrator has never run in a recorded eval.
2. **spec-review E6** and the **research / constitution lenses** have never run.
3. **Fix rounds 2–4 and the model step** have never run live anywhere.
4. The **scout's map** is never judged.
5. No case would notice a role running on a different model unless that changed a criterion outcome; all 138 passing criteria have passed only once each (the repeat-run cases — B1, E2 (review) — repeated for other reasons).

`tools/evals.py` usage, in three lines:

- `evals.py list` prints each case's latest result state — `none`, `unstamped`, `stale` or `fresh` — and is the D-067 check for what to delete.
- `evals.py run <skill>/<case-id> [--overwrite]` executes and records a mechanical case; for a conversational case (all 34) it prints the session procedure and, where `Check C<n>` bullets exist, a dry-run sheet only ("dry run only — run the session, then record with: validate", `tools/evals.py:333`).
- `evals.py validate <skill>/<case-id> [transcript] [--contract-bent T] [--repo DIR] [--overwrite]` runs the Check bullets against `--repo`, merges them with the transcript's `- C<n>: pass|fail — evidence` lines (a check wins over the observer; a contradiction is a finding) and writes the dated result file; `evals.py report` prints coverage, freshness and pass-rate per skill.

What a validating re-run of a changed assignment would additionally need: a harness where the brief's `model:` reaches the spawn (§4.8); `--harness` passed so the ledger's `harness` is not `unknown`; the answering model read "off the harness's own session or spawn log, never the agent's self-report" (`HARNESS-FACTS.md:70`, `:85`); and somewhere outside the result file to write it, since the carrier has no field.

---

## 8. Evidence gaps the owner should know about before locking an assignment

1. **No answering model, anywhere.** Results, observations, telemetry, retro and ledgers record at most the brief's `model:` line. `model-scorecard` Q1 names the gap; D-075, D-068 and D-087 each state that "nothing verifies which model answered"; `HARNESS-FACTS.md:85` lists it as an open assumption.
2. **The only two tier decisions cite no run.** D-012 calls the split "a considered choice"; D-016 rests on role character, a "15×" estimate and a ladder that has since changed shape (two escalation rounds → one). Neither has an evidence record to align with or against.
3. **No negative outcome to explain.** 138 of 139 latest criteria pass; the one fail is a flow defect. The single role-quality event on record (quality lens severity, 2026-10-04) was cured by a brief edit. There is no observed instance of a cheap model being too weak or a strong model being wasted.
4. **Fix-round rate has no variance.** Every recorded round count is 0, except the deleted 2026-10-05 real-repo run (2 of 3 tasks at round 1) and the planted round-1 cases. D-016's own "cost if wrong" test cannot be evaluated from this data.
5. **The round-4 step has never run, and cannot be measured as built.** The ledger records the brief's line even on the step-up round (`GLOSSARY.md:23`); `<model>+1` is resolved by no runner on any harness (`HARNESS-FACTS.md:78`); spawn-time override is unverified on every harness (`HARNESS-FACTS.md:70-77`).
6. **No sample to make a rate from.** Five implementer digests with a ledger row exist in total (§2.4), spread over two `harness` values of which one is `unknown`. `model-scorecard` Q6 (minimum sample) has no answer and no data to answer it with.
7. **Some recorded runs did not exercise a spawned role at all.** spec-design e1 and spec-review e5 were played inline; the 2026-11-27 "developer" digests came from an agent whose reported tools are not the `spec-developer` brief's (§2.4). Results therefore say little about how a role behaves on its own `model:`.
8. **The newest results are scratch-only and operator-driven**, with scripted human yeses (`spec-build/observations/open-items.md:14-21`; `spec-release/observations/open-items.md:43-50`). The only real-repo pipeline record was deleted at the split and names no model (§2.5).
9. **Effort has never been tried.** Both `effort: low` lines were removed at D-036 with a test that now forbids them on the five archetypes; `omp-defs.py` would drop `medium` and `high` silently; no rubric dimension scores effort; no harness fact records what an effort line does on any harness except omp's `thinking-level`.
10. **No cost or token data can exist under the current contract.** Telemetry is counts only; "Tokens are not budgeted — no harness reports them to the kit" (D-080). A "strong model being wasted" cannot be observed, only argued.
11. **The brief's line is not portable across the owner's harnesses.** It is forced to `inherit` on Droid, dropped on opencode and Kilo, collapsed to `@smol` on omp; no skill text says what `complexity` a Droid Task call should carry. An assignment expressed only as a `model:` line is decisive on Claude Code and agy only.
12. **A change has a known blast radius, not an evidence bar**: `test_tiered_set_matches_decisions_012_and_016`, the thinking-level pin, the Droid `model: inherit` pin, grade.py A3 (real ids penalised, `sonnet` alone exempt), byte-identical twin briefs, a new D-### under C-05, regenerated surfaces, and seven stamped eval results staled by the edit itself.
13. **What would close the gap first** (my inference from the above, not a recorded plan): one recorded run per candidate step on a harness that honours the line, with `--harness` passed and the answering model copied from the harness log into the result — which needs the `model-scorecard` Q1 answer and, for a three-step scale, an omp mapping that does not collapse two steps into `@smol`.
