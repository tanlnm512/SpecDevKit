# spec-define — task inventory and model/effort evidence

Scope note: paths are relative to `/Users/lnmtan/Projects/others/SpecDevKit/`; `skills/spec-define/` is abbreviated `D/`. Ladder used throughout: **model step** = economy (cheap alias — today `sonnet`, which `tools/omp-defs.py` maps to omp `@smol`) | standard (`inherit`, the session's model) | frontier (one step up, `<model>+1`); **effort** = reasoning effort low | medium | high. "Today" = the brief's frontmatter plus the absence of an `effort:` line. Payload sizes are `wc -c` of the shipped files; token counts are estimates. Terminology caution: the kit's `**Effort**` header in intent.md is an *effort tier* (standard | large, an agent-count guess — `GLOSSARY.md:45`), a different thing from the reasoning effort scored here.

## 1. What the skill does and how it spawns

- The suite's intake: a raw idea (or a spec-discover handoff) becomes one validated `specs/<name>/intent.md`; "The run is analyst → grill → gate → handoff; the stop is hard." (`D/SKILL.md:19-24`).
- Five steps: 1 scaffold-lite (one file from the template, § Problem in the user's words, `**Type**` from the ask) · 2 probe the repo · 3 grill the frontier in rounds · 4 the gate `check.py --intent-only` · 5 handoff `/spec-design <name>` (`D/SKILL.md:42-141`).
- One archetype: `spec-analyst` (`D/agents/analyst.md`) — `model: sonnet`, `tools: Read, Grep, Glob, Bash, Write, Edit, WebSearch, WebFetch, Skill`, no `effort:` line (`D/agents/analyst.md:13-14`). Byte-identical with spec-design's copy (`cmp` verified; `tools/tests/test_parity.py:40-41`).
- Spawned only for "substantial probing" in step 2 and for a re-scout (`--emit-spawns --repair intent`): one spawn per run, none when "A small repo is grepped directly by the session" (`D/SKILL.md:63-72`).
- Payload: brief body (3,900 B) + shared protocol (4,048 B) + the intent lens section (2,260 B) + inputs (spec dir, repo, intent.md path, § Problem verbatim, optional brainstorm handoff path) (`D/scripts/graph.py:1754-1796`); ≈ 10 KB (≈ 2.5–3k tokens, estimate) plus whatever the probes read.
- Return: writes the `**Baseline**:` header, § Constraints and § Questions markers into intent.md, then a `tools:` first line and `digest: intent grounded <n> facts · markers <n> open · session FAILs <n> · unknowns <n>`, validated by `digests.py validate analyst intent --require-tools` (`D/protocol/lenses.md:34-48`).
- The intent span spawns the intent node alone; the research and constitution lenses are never spawned here (`D/scripts/graph.py:515-516`; `D/decisions/023`).
- The grill, the closures, the gate and the handoff are the session's own: "the analyst asks the user nothing and closes no question" (`D/SKILL.md:77-78`).
- No distinct bug path: a bug only sets `**Type**` (plus hotfix lineage seeds) (`D/SKILL.md:48-52`).

## 2. Units

### orchestrator — intake probe (step 1 scaffold-lite + step 2 probe dispatch)

**What it does** · Derives the name, creates exactly one file from `templates/intent.md` with the ask verbatim in § Problem and `**Type**` set; probes the repo for ground truth and the baseline; for substantial probing emits the analyst payload (`graph.py … --emit-spawns --span intent`), spawns it, and validates the returned digest before reading it. For a small repo the session does the probe itself.
**Inputs / payload** · The ask; an optional `brainstorms/<name>.md`; the repo.
**Output contract** · `specs/<name>/intent.md` from the template; one emitted payload under `specs/<name>/spawns/`; a schema-valid analyst digest.
**Current model / effort** · Session model; no effort line (SKILL.md carries no model/effort fields — `tools/plugin-manifest.py:49`).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low | medium | low | low | low | mechanical (`check.py --intent-only` placeholder/type/section checks at the gate; `digests.py validate analyst intent --require-tools`) | fix-rounds (re-spawn) | 1 (0 when the session probes itself) |

Evidence:
- `D/SKILL.md:45-48 — "create exactly one file: `specs/<name>/intent.md`, copied from this skill's `templates/intent.md`, with the idea in § Problem in the user's words (the analyst's payload carries that section)"`
- `D/SKILL.md:58-60 — "Facts are never the user's job. Before any question is asked, probe the repo for ground truth — what already exists toward this idea (prior art, adjacent code, configs), what the constraints' reality is"`
- `D/SKILL.md:71-72 — "A small repo is grepped directly by the session."`
- `D/SKILL.md:76-77 — "Validate it against its schema before reading it (protocol/shared-protocol.md)."`
- `D/decisions/024-validate-the-analysts-digest-before-reading-it.md:13-16 — "exit 0 valid, exit 1 with the problems. A malformed digest is a fix and run again: the problems go back to the same analyst and the spawn re-runs; it burns no round, opens no question, and no count is read from it."`

**Recommended** · standard · low.
**Rationale** · Scaffold-and-transcribe plus a dispatch decision: low reasoning. Precision is medium because the `**Type**` words are refused by the checker and the digest line is schema-strict, and both failures are mechanical with a free re-spawn. Note the two execution paths: when the session greps itself it performs the analyst's medium-reasoning job at the session's step, so the brief's `sonnet` only ever applies on the spawned path.
**Confidence** · high.
**Open questions** · What "substantial" means is left to the session — no threshold is stated, so how often the analyst actually spawns is unrecorded.

### orchestrator — grilling rounds (design tree, frontier, recommended answers, closures)

**What it does** · Maps the idea's gaps against the template sections as a design tree; each round asks the whole frontier — numbered, titled, why it matters, 2–3 options, a recommended answer worded so "yes" accepts it — through the harness's structured question tool or the printed ❓ block; writes the round's markers into intent.md first; closes each question exactly one way (answered / deferred / named assumption, the last two only on the user's assent); recomputes until the frontier is empty; offers a split around round 4.
**Inputs / payload** · `references/grilling.md` (118 lines) read by the session; intent.md with the analyst's facts and candidate gaps; the growing conversation; the repo for facts that surface.
**Output contract** · The ❓/➡️/--- block; `[NEEDS CLARIFICATION: …]` markers the gate's bracket scan reads; closure lines in § Questions; Scope out and Assumptions with assent.
**Current model / effort** · Session model; no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | high | high | medium | medium | both (mechanical: `check.py --intent-only` fails any open marker; human: every round is a HUMAN gate, deferrals and assumptions need assent) | fix-rounds (unanswered questions re-asked; tree recomputed) | 0 (+ optional scoped re-probes) |

Evidence:
- `D/references/grilling.md:18-25 — "Map the draft's gaps … as a **design tree**: every open decision branches into the decisions that hang off it. Work the tree in **rounds**. The **frontier** is every question whose prerequisites are already settled"`
- `D/references/grilling.md:69-72 — "Word each question so **"yes" accepts the recommended answer** — the user can confirm the ➡️ with one word."`
- `D/SKILL.md:100-101 — "A deferral or assumption closes a question only on the user's explicit assent — your recommendation alone never does."`
- `D/SKILL.md:95-96 — "The pass ends when the frontier is EMPTY, never at a question count."`
- `D/decisions/022-grill-privileged-paths-and-boundaries.md:4-7 — "The question that mattered — who may invoke the bypass, and how the system verifies it from the caller rather than from a field the caller writes — surfaced only in the second contract review, after six documents were written."`
- `D/decisions/022-grill-privileged-paths-and-boundaries.md:20-22 — "a privilege question is asked at intake, where its answer costs one line in intent.md, not at review, where it costs a re-draft of every document."`
- `D/evals/results/2026-10-27-i1.md:14 — "grilling ran in two frontier rounds of numbered ❓ questions each carrying a ➡️ recommended answer (Q1–Q4 then Q5–Q9 …)"`
- `D/observations/rule-ledger.md:19 — "Held by machinery: 3 of 7."`

**Recommended** · standard · high.
**Rationale** · Requirements analysis of the open-ended kind: the session decides what is still undecided, proposes a defensible answer for each, and reshapes the tree after every answer — high reasoning, high precision (markers are machine-read; the picker needs options). The characteristic miss is silent at this skill's gate: a question never asked leaves no marker, so the gate passes, and D-022 shows it resurfacing six documents later. It stays at standard rather than frontier because every adopted answer is the user's own and each round is a human gate. Effort high.
**Confidence** · medium (reasoning class is well evidenced; no recorded run varies the session model).
**Open questions** · The session model is not settable from the kit: a frontier step here is a session-level choice for the whole run. Could the intent template's `**Effort**: standard | large` guess serve as the signal for "run this intake on the frontier step" (it is an effort tier today — a different ladder, per `GLOSSARY.md:45`)?

### orchestrator — non-answer hard stop

**What it does** · When a round comes back empty, skipped or harness-resolved, prints the round exactly as formatted and ends the turn — adopts no recommendation, resolves no marker, spawns nothing; resumes from intent.md when answers arrive (gate first: stale baseline → re-probe, open markers → re-ask, green → hand off).
**Inputs / payload** · The unanswered round; intent.md's open markers.
**Output contract** · The verbatim ❓ round; no change to intent.md.
**Current model / effort** · Session model; no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low | medium | medium | low | high (if violated) | mechanical (open markers keep `check.py --intent-only` at exit 1 and the intent node blocked) | none (the turn ends) | 0 |

Evidence:
- `D/SKILL.md:110-114 — "**The non-answer rule (hard stop).** A round put to the user is a HUMAN gate. An empty, skipped, or harness-resolved reply is not an answer: print the round exactly as formatted and end the turn — do not adopt the recommended answers, do not resolve markers, do not spawn anything."`
- `D/decisions/018-unanswered-clarify-hard-stop.md:22-27 — "a ZCode autonomous run called `AskUserQuestion` with two clarify questions; the harness resolved the call unanswered in 0.3s with "continue using your best judgment"; the orchestrator adopted both recommendations as FR rulings and rewrote the NEEDS CLARIFICATION marker itself — a spec the user never agreed to, laundered through the clarify loop's own closure rule."`
- `D/decisions/018-unanswered-clarify-hard-stop.md:46-49 — "the graph's existing behavior (markers hold the spec node) already enforces the stop mechanically once the orchestrator stops resolving markers itself."`
- `D/evals/results/2026-10-27-i2.md:14 — "the engine reports the intent node blocked and `--launch-check` returns "frontier_agents": [], "payloads": 0, weight "held" — no spawn could fire, and none did."`
- `D/observations/rule-ledger.md:15 — "| An unanswered round is never adopted | SKILL.md hard stop 2 | prose |"`

**Recommended** · standard · low.
**Rationale** · No reasoning at all — it is an instruction-adherence rule, and the kit's one recorded intake failure (D-018) is a model talking itself into self-serving the answers. Blast is high if violated (a spec the user never agreed to) and the mechanical hold only works once the session stops resolving markers itself; the rule ledger still classes it as prose. This is the step that argues against running the intake session on an economy step, independent of reasoning depth.
**Confidence** · high (scores); the D-018 run's model is unrecorded, so the link to model strength is an inference.
**Open questions** · Would a rule-ledger upgrade (a mechanical check that markers written before a non-answer are byte-identical after it, as eval I2 C2 does by hand) remove the dependence on the session's instruction-following?

### orchestrator — authoring and validating intent.md (closures + the gate)

**What it does** · Folds each answer into Problem, Audience, Constraints, FR seeds and the one `NFR seeds` line; records every closure as its own line; writes Scope out and Assumptions only with assent; consumes the brainstorm handoff's seeds verbatim when present; runs `python3 <skill_dir>/scripts/check.py specs/<name> --intent-only`, fixes each named failure and reruns until exit 0.
**Inputs / payload** · intent.md with the analyst's evidence; the whole grill; an optional `brainstorms/<name>.md`.
**Output contract** · A green gate: no placeholder, no open marker, a known `**Type**`, non-empty Problem / Audience / Constraints / FR seeds with ≥ 1 `- **FR-###**:` seed, a resolvable and fresh `**Baseline**: <version> @ <sha>`.
**Current model / effort** · Session model; no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | high | high | medium | medium | both (mechanical: `check.py --intent-only`; human: assent on every deferral and assumption) | fix-rounds (fix-and-rerun) | 0 |

Evidence:
- `D/SKILL.md:30-33 — "its problem statement, personas, and MVP features seed Problem/Audience/FR seeds verbatim — the grilling then pressures those seeds against the actual repo, not the brainstorm's assumptions of it."`
- `D/SKILL.md:126-130 — "The gate must exit 0: it refuses surviving placeholders, open NEEDS CLARIFICATION markers, an empty Problem, Audience, Constraints, or FR seeds section (≥1 `- **FR-###**:` seed), a baseline sha the repo cannot resolve, and a stale baseline"`
- `D/scripts/check.py:536-541 — "(failures, notes) for the intent artifact's refusal families: unfilled/empty artifact, surviving template placeholders, open NEEDS CLARIFICATION markers … an empty required section or no FR seed, a baseline sha the repo cannot resolve, and baseline staleness"`
- `D/SKILL.md:134-135 — "The green gate is the validation — there is no status flag to flip."`
- `D/SKILL.md:140-141 — "Stopping here is the contract — spec-design's span gate refuses a red intent."`
- `D/references/grilling.md:117-118 — "One ambiguity caught here is one ambiguity a downstream agent never sees."`

**Recommended** · standard · high.
**Rationale** · Cross-document synthesis (analyst facts, the user's answers, the handoff's seeds) into EARS-shaped seeds under a checker-read template: high reasoning, high precision. Blast is medium — intent.md seeds the whole spec. Not frontier: every shape failure is named and fixable with a rerun, and no closure lands without the user's assent. What the gate does not see is semantic: whether an answer was folded faithfully, whether an FR seed is testable, whether a recorded fact is true (by reading `intent_failures`, `D/scripts/check.py:533-634`, none of its families re-checks evidence text — inference).
**Confidence** · medium-high.
**Open questions** · Should the session show the user the folded artifact (not only the rounds) before the gate, since the semantic layer has no mechanical check?

### orchestrator — the bugfix deltas path (as documented: none)

**What it does** · On a bug ask, sets `**Type**: bugfix` (or `hotfix`) from the ask and, for a hotfix, seeds the lineage targets the ask names (`**Hotfix for**`, `**Fixes spec**`). Nothing else differs: the same analyst intent lens, the same grill, the same gate.
**Inputs / payload** · The ask.
**Output contract** · The header on intent.md; unknown words refused by the checker.
**Current model / effort** · Session model; no effort line. No bug-specific analyst step exists to tier.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low | medium | low | low | low | mechanical (`check.py` `type_problems` on intent.md) | fix-rounds | 0 |

Evidence:
- `D/SKILL.md:48-52 — "the `**Type**` header set from the ask (feature | bugfix | hotfix | refactor | upgrade; spec.md inherits it). On a hotfix ask, also seed every lineage target the ask names — `**Hotfix for**: <tag>` and/or `**Fixes spec**: <name>`."`
- `README.md:36 — "| define | `/spec-define <name>` | requirements intake — probes the repo, grills the user until the question frontier is empty, lands a validated `intent.md` (a bug takes the bugfix deltas) |"` (and `README.md:406`, same clause)
- `skills/spec-design/decisions/056-sdlc-coverage-in-define-and-design.md:16-18 — "intent.md carries the same line. Absent reads feature; check.py refuses any other word. The lenses' bugfix deltas key on `bugfix | hotfix`"`
- `skills/spec-design/protocol/lenses.md:119-122 — "`**Type**: bugfix | hotfix`: ground the bug itself — location (file:symbol, verbatim), suspected-cause evidence, existing regression coverage; run the repro command and paste the red output."`
- `D/protocol/lenses.md:23-39 — "1. Scope the idea's touched areas from § Problem … 2. Probe those areas only"` (no bug-specific step in the intent lens method)

**Recommended** · standard · low (the orchestrator's header step; nothing to tier separately).
**Rationale** · The parent brief's "a bug takes the bugfix deltas" is not a spec-define path. The skill sets only the work-type header; the deltas themselves are spec-design's lenses (D-056, the tech lens), keyed on the header spec-define writes. So a bug intake runs the same units at the same steps as a feature intake today.
**Confidence** · high (that no distinct path exists — a grep of `D/` for `bugfix|delta` finds only the header, the template comment and the checker's type check).
**Open questions** · The README over-claims against the skill's contract, or the intent lens under-specifies: should the intent lens carry a bug delta (reproduce, locate, root-cause evidence)? If added, that step is root-cause diagnosis — the rubric's high class — and would push the intent lens toward standard.

### orchestrator — handoff to spec-design

**What it does** · The run's final message names the artifact path and `/spec-design <name>`; the commit is the user's; the skill stops.
**Inputs / payload** · The green intent.md.
**Output contract** · A message; no file; no outward action.
**Current model / effort** · Session model; no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low | low | low | low | low | mechanical (spec-design's span gate refuses a red intent, exit 4) | none | 0 |

Evidence:
- `D/SKILL.md:139-141 — "The run's final message names the artifact path and the next step: `/spec-design <name>`. The commit is the user's, always. Stopping here is the contract — spec-design's span gate refuses a red intent."`
- `D/scripts/graph.py:524 — "SPAN_HANDOFF = {"intent": ("shape", "/spec-design"),"`
- `D/SKILL.md:145-148 — "**Never author the docset.** intent.md is the only file this skill writes under `specs/`."`

**Recommended** · standard · low.
**Rationale** · A message naming the next command; nothing outward or irreversible (the commit is the user's), and the next skill refuses a red artifact mechanically. Heuristic 4 (outward actions) does not apply.
**Confidence** · high.
**Open questions** · None.

### analyst — intent lens (the survey probe)

**What it does** · Scopes the idea's touched areas from § Problem; probes only those areas; records for each what exists, what is PARTIAL (the precise missing piece) and the constraints that bind the idea, with verbatim evidence; sorts every gap into a grounded fact or a candidate gap (a `[NEEDS CLARIFICATION: …]` marker); writes the `**Baseline**:` header; self-checks with `check.py --intent-only`; returns the one-line digest.
**Inputs / payload** · Brief body 3,900 B + shared protocol 4,048 B (no section dropped — the brief's headings differ) + the intent lens section 2,260 B + inputs (spec dir, repo, intent.md path, § Problem verbatim, optional handoff path). ≈ 10 KB plus the evidence it reads.
**Output contract** · Writes into intent.md only (Baseline header, § Constraints, § Questions); `tools:` first line; `digest: intent grounded <n> facts · markers <n> open · session FAILs <n> · unknowns <n>`; the digest file as its final action (`D/scripts/graph.py:1786-1795`).
**Current model / effort** · `model: sonnet`, no `effort:` line (`D/agents/analyst.md:13`). The research lens is never spawned here: `D/decisions/023-optional-external-skills-and-their-fallbacks.md:8-13 — "This package carries only the intent lens section (`protocol/lenses.md`) and its span spawns the intent node alone (`graph.py` `SPAN_AGENT_NODES`); `--repair` refuses a node whose lens the package lacks (`tests/test_intent_flow.py`). The research lens is spec-design's, so the line never runs from this skill."`; `D/scripts/graph.py:515-516 — "SPAN_AGENT_NODES = {"intent": frozenset({"intent"}),"`.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | high | medium | medium | medium | mechanical (`digests.py validate analyst intent --require-tools`; `check.py --intent-only` self-check and gate — shape and baseline only) | fix-rounds (malformed → re-spawn with the problems; missing writer → failed spawn, re-spawn) | 1 (+ 1 per `--repair intent` re-scout) |

Evidence:
- `D/protocol/lenses.md:26-30 — "Probe those areas only: grep/read (`rg`) the codebase for each …; paste evidence verbatim. For each area record: what exists, what's PARTIAL (the precise missing piece), and the constraints that bind the idea (conventions, contracts, couplings the code already pins)."`
- `D/protocol/lenses.md:31-33 — "Sort every gap: where the repo itself answers "already handled" it is a grounded fact — never a question; a genuine judgment call the idea leaves open is a candidate gap for the session's grill."`
- `D/agents/analyst.md:97 — "- No recommendations, no solutioning — status and evidence only"`
- `D/protocol/lenses.md:47-48 — "**Digest**: `digest: intent grounded <n> facts · markers <n> open · session FAILs <n> · unknowns <n>`"`
- `D/scripts/digests.py:127-130 — ""analyst": { "intent": ( … ("markers", _kind("`<n> open`", r"\d+\s+open")),"`; `:180 — ""analyst": (("Write", "Edit"),),"` (a file writer is the one required tool)
- `D/decisions/025-require-the-analysts-tools-report.md:20-21 — "exit 3 is a failed spawn: spawn again on a type or harness that holds the tool."`
- `D/protocol/lenses.md:41-45 — "**Exit**: run `check.py <spec-dir> --intent-only` and fix every FAIL on your own writes … It will not exit 0 and must not: open-marker FAILs remain by design"`
- `skills/spec-design/decisions/065-intent-seeds-the-first-grounding.md:18-20 — "Under that block the tech lens takes intent evidence verbatim for an item whose cited file is unchanged and re-runs that item's verify command instead of re-grepping"`; `:36-37 — "Evidence quality now depends on the intent lens's verbatim rule, which `check.py --intent-only` already holds."`
- `skills/spec-design/decisions/012-omp-model-tiering.md:44-46 — "cheap model alone for researcher (search-and-synthesize, less need for the deepest reasoning tier but still real judgment about source relevance)"`
- `skills/spec-design/decisions/016-round-one-cheap-tier.md:29-31 — "The instruction-following argument for the flagship tier was strongest before those mechanical teeth existed; they now exist."`
- `D/evals/results/2026-10-27-i1.md:13 — "scouting established the repo facts with real probes (`rg -i "rate.?limit|throttl|429|too many"` → no matches; … `git rev-parse --short HEAD` → `31df145`)"`

**Recommended** · economy · medium (target; today no line — see rationale).
**Rationale** · Analysis inside a fixed method with one real judgement (the fact-versus-decision sort): medium reasoning, which the heuristic maps to standard. It stays one step cheaper under heuristic 3 as a stated deviation from heuristic 2: every high-precision surface here (the digest line, the marker vocabulary, the baseline header) is mechanically validated and a failure is a free re-spawn (D-024, D-025), the same teeth that let D-016 tier the parser-exact task-breaker down, and the judgement class is D-012's "researcher". Effort: medium is the rubric's answer, but only `effort: low` is acted on and `low` would sharpen the one silent risk — a gap mis-sorted as "already handled" never reaches the grill, and a wrong fact in § Constraints rides into spec-design as INTENT SEED.
**Confidence** · medium. No recorded eval names an analyst spawn (a grep of `D/evals/results/` for `analyst|spec-analyst` finds nothing; I1 and I3 describe session-run probes), so neither tier has a recorded run behind it.
**Open questions** · The step is per archetype, not per lens: the brief is byte-identical with spec-design's and serves the intent, research and constitution lenses, so a spec-define-only change is impossible without splitting the twins. The brief's `WebSearch`/`WebFetch`/`Skill` tools serve lenses this skill never spawns (`D/decisions/023:18-19`). On Droid, Kilo and opencode the `sonnet` line is dropped (see § 5) — is the economy decision meant to be portable?

## 3. Skill-level summary

| unit | lens/step | reasoning | precision | blast | downstream check | today (model/effort) | balanced recommendation | cost-first variant | quality-first variant | confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| orchestrator | intake probe (steps 1–2) | low | medium | low | mechanical (gate; digest schema) | session / none | standard / low | — | — | high |
| orchestrator | grilling rounds | high | high | medium | both (`check.py --intent-only` + human gate per round) | session / none | standard / high | — | frontier / high (session-level only) | medium |
| orchestrator | non-answer hard stop | low | medium | high (if violated) | mechanical (markers hold the node) | session / none | standard / low | — | — | high |
| orchestrator | authoring + validating intent.md | high | high | medium | both (`check.py --intent-only` + assent) | session / none | standard / high | — | frontier / high (session-level only) | medium-high |
| orchestrator | bugfix deltas path | low | medium | low | mechanical (type words) | session / none | standard / low (no deltas exist here) | — | — | high |
| orchestrator | handoff to spec-design | low | low | low | mechanical (spec-design refuses red, exit 4) | session / none | standard / low | — | — | high |
| analyst | intent lens (survey probe) | medium | high | medium | mechanical (schema + gate; shape and baseline only) | sonnet / none | economy / medium (no line today) | economy / low (not recommended) | standard / medium | medium |

## 4. JSON

```json
[
  {
    "skill": "spec-define",
    "unit": "orchestrator",
    "lens_or_step": "intake probe (step 1 scaffold-lite + step 2 probe dispatch)",
    "what_it_does": "Derives the name, creates specs/<name>/intent.md from the template with the ask verbatim in Problem and the Type header; probes the repo for facts and the baseline; for substantial probing emits the analyst payload, spawns it and validates the returned digest before reading it; a small repo is grepped by the session itself.",
    "current_model": "session model (no brief; SKILL.md carries no model field)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "low",
    "format_precision": "medium",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "low",
    "downstream_verification": "mechanical (check.py --intent-only placeholder/type/section checks at the gate; digests.py validate analyst intent --require-tools)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": "1 (0 when the session probes itself)",
    "recommended_model_step": "standard",
    "recommended_effort": "low",
    "rationale": "Scaffold-and-transcribe plus a dispatch decision. The Type words are refused by the checker and the digest line is schema-strict; both failures are mechanical with a free re-spawn. When the session greps itself it does the analyst's medium-reasoning job at the session's step, so the brief's sonnet applies only on the spawned path.",
    "confidence": "high",
    "evidence": [
      "skills/spec-define/SKILL.md:45-48 — \"create exactly one file: `specs/<name>/intent.md`, copied from this skill's `templates/intent.md`, with the idea in § Problem in the user's words\"",
      "skills/spec-define/SKILL.md:71-72 — \"A small repo is grepped directly by the session.\"",
      "skills/spec-define/SKILL.md:76-77 — \"Validate it against its schema before reading it (protocol/shared-protocol.md).\"",
      "skills/spec-define/decisions/024-validate-the-analysts-digest-before-reading-it.md:13-16 — \"A malformed digest is a fix and run again: the problems go back to the same analyst and the spawn re-runs; it burns no round\""
    ]
  },
  {
    "skill": "spec-define",
    "unit": "orchestrator",
    "lens_or_step": "grilling rounds (design tree, frontier, recommended answers, closures)",
    "what_it_does": "Maps the idea's gaps as a design tree; each round asks the whole frontier with numbered questions, options and a recommended answer through the structured question tool or the printed block; writes markers first; closes each question answered, deferred or assumed (the last two on the user's assent); recomputes until the frontier is empty.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "high",
    "exploration_breadth": "medium",
    "blast_radius": "medium",
    "downstream_verification": "both (mechanical: check.py --intent-only fails any open marker; human: every round is a HUMAN gate, deferrals and assumptions need assent)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Open-ended requirements analysis: deciding what is undecided, proposing a defensible answer for each, reshaping the tree per answer. The characteristic miss is silent at this gate (a question never asked leaves no marker; D-022 shows it resurfacing six documents later), but every adopted answer is the user's own and each round is a human gate: standard, effort high.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-define/references/grilling.md:18-25 — \"Map the draft's gaps … as a **design tree**: every open decision branches into the decisions that hang off it. Work the tree in **rounds**. The **frontier** is every question whose prerequisites are already settled\"",
      "skills/spec-define/SKILL.md:100-101 — \"A deferral or assumption closes a question only on the user's explicit assent — your recommendation alone never does.\"",
      "skills/spec-define/decisions/022-grill-privileged-paths-and-boundaries.md:4-7 — \"surfaced only in the second contract review, after six documents were written.\"",
      "skills/spec-define/decisions/022-grill-privileged-paths-and-boundaries.md:20-22 — \"a privilege question is asked at intake, where its answer costs one line in intent.md, not at review, where it costs a re-draft of every document.\"",
      "skills/spec-define/evals/results/2026-10-27-i1.md:14 — \"grilling ran in two frontier rounds of numbered ❓ questions each carrying a ➡️ recommended answer (Q1–Q4 then Q5–Q9 …)\""
    ]
  },
  {
    "skill": "spec-define",
    "unit": "orchestrator",
    "lens_or_step": "non-answer hard stop",
    "what_it_does": "On an empty, skipped or harness-resolved round, prints the round exactly as formatted and ends the turn; adopts no recommendation, resolves no marker, spawns nothing; resumes from intent.md when answers arrive.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "low",
    "format_precision": "medium",
    "context_volume": "medium",
    "exploration_breadth": "low",
    "blast_radius": "high (if violated: a spec the user never agreed to)",
    "downstream_verification": "mechanical (open markers keep check.py --intent-only at exit 1 and the intent node blocked)",
    "self_correction_available": "none",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "low",
    "rationale": "An instruction-adherence rule, not a reasoning task; the kit's one recorded intake failure (D-018) is a model self-serving the recommended answers. The mechanical hold works only once the session stops resolving markers itself, so this is the step that argues against an economy session for intake.",
    "confidence": "high",
    "evidence": [
      "skills/spec-define/SKILL.md:110-114 — \"**The non-answer rule (hard stop).** A round put to the user is a HUMAN gate. An empty, skipped, or harness-resolved reply is not an answer: print the round exactly as formatted and end the turn — do not adopt the recommended answers, do not resolve markers, do not spawn anything.\"",
      "skills/spec-define/decisions/018-unanswered-clarify-hard-stop.md:22-27 — \"the harness resolved the call unanswered in 0.3s with \"continue using your best judgment\"; the orchestrator adopted both recommendations as FR rulings and rewrote the NEEDS CLARIFICATION marker itself — a spec the user never agreed to\"",
      "skills/spec-define/evals/results/2026-10-27-i2.md:14 — \"the engine reports the intent node blocked and `--launch-check` returns \"frontier_agents\": [], \"payloads\": 0, weight \"held\" — no spawn could fire, and none did.\"",
      "skills/spec-define/observations/rule-ledger.md:15 — \"| An unanswered round is never adopted | SKILL.md hard stop 2 | prose |\""
    ]
  },
  {
    "skill": "spec-define",
    "unit": "orchestrator",
    "lens_or_step": "authoring and validating intent.md (closures + the gate)",
    "what_it_does": "Folds each answer into Problem, Audience, Constraints, FR seeds and the NFR seeds line; records every closure; writes Scope out and Assumptions only with assent; seeds from the brainstorm handoff verbatim when present; runs check.py --intent-only and fixes each named failure until exit 0.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "high",
    "exploration_breadth": "medium",
    "blast_radius": "medium",
    "downstream_verification": "both (mechanical: check.py --intent-only; human: assent on every deferral and assumption)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Cross-document synthesis (analyst facts, the user's answers, the handoff's seeds) into EARS-shaped seeds under a checker-read template. Blast medium: intent.md seeds the whole spec. Not frontier: every shape failure is named and rerun-able, and no closure lands without assent. The gate checks shape and baseline, not whether an answer was folded faithfully.",
    "confidence": "medium-high",
    "evidence": [
      "skills/spec-define/SKILL.md:126-130 — \"The gate must exit 0: it refuses surviving placeholders, open NEEDS CLARIFICATION markers, an empty Problem, Audience, Constraints, or FR seeds section (≥1 `- **FR-###**:` seed), a baseline sha the repo cannot resolve, and a stale baseline\"",
      "skills/spec-define/SKILL.md:30-33 — \"its problem statement, personas, and MVP features seed Problem/Audience/FR seeds verbatim — the grilling then pressures those seeds against the actual repo\"",
      "skills/spec-define/SKILL.md:134-135 — \"The green gate is the validation — there is no status flag to flip.\"",
      "skills/spec-define/references/grilling.md:117-118 — \"One ambiguity caught here is one ambiguity a downstream agent never sees.\""
    ]
  },
  {
    "skill": "spec-define",
    "unit": "orchestrator",
    "lens_or_step": "bugfix deltas path (as documented: none — only the Type header)",
    "what_it_does": "On a bug ask, sets the Type header (bugfix or hotfix) and, for a hotfix, seeds the lineage targets the ask names. Nothing else differs: the same analyst intent lens, grill and gate. The bugfix deltas themselves are spec-design's lenses.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "low",
    "format_precision": "medium",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "low",
    "downstream_verification": "mechanical (check.py type_problems on intent.md)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "low",
    "rationale": "No distinct path exists in this skill to tier: a bug intake runs the same units at the same steps as a feature intake. README's '(a bug takes the bugfix deltas)' describes spec-design's lenses (D-056), keyed on the header spec-define writes.",
    "confidence": "high",
    "evidence": [
      "skills/spec-define/SKILL.md:48-52 — \"the `**Type**` header set from the ask (feature | bugfix | hotfix | refactor | upgrade; spec.md inherits it). On a hotfix ask, also seed every lineage target the ask names\"",
      "README.md:36 — \"requirements intake — probes the repo, grills the user until the question frontier is empty, lands a validated `intent.md` (a bug takes the bugfix deltas)\"",
      "skills/spec-design/decisions/056-sdlc-coverage-in-define-and-design.md:16-18 — \"intent.md carries the same line. Absent reads feature; check.py refuses any other word. The lenses' bugfix deltas key on `bugfix | hotfix`\"",
      "skills/spec-design/protocol/lenses.md:119-122 — \"`**Type**: bugfix | hotfix`: ground the bug itself — location (file:symbol, verbatim), suspected-cause evidence, existing regression coverage; run the repro command and paste the red output.\""
    ]
  },
  {
    "skill": "spec-define",
    "unit": "orchestrator",
    "lens_or_step": "handoff to spec-design",
    "what_it_does": "The final message names the artifact path and /spec-design <name>; the commit is the user's; the skill stops.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "low",
    "format_precision": "low",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "low",
    "downstream_verification": "mechanical (spec-design's span gate refuses a red intent, exit 4)",
    "self_correction_available": "none",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "low",
    "rationale": "A message naming the next command; nothing outward or irreversible (the commit is the user's), and the next skill refuses a red artifact mechanically.",
    "confidence": "high",
    "evidence": [
      "skills/spec-define/SKILL.md:139-141 — \"The run's final message names the artifact path and the next step: `/spec-design <name>`. The commit is the user's, always. Stopping here is the contract — spec-design's span gate refuses a red intent.\"",
      "skills/spec-define/scripts/graph.py:524 — \"SPAN_HANDOFF = {\"intent\": (\"shape\", \"/spec-design\"),\""
    ]
  },
  {
    "skill": "spec-define",
    "unit": "analyst",
    "lens_or_step": "intent lens (survey probe)",
    "what_it_does": "Scopes the idea's touched areas from Problem, probes only those areas, records what exists / what is PARTIAL / the binding constraints with verbatim evidence, sorts each gap into a grounded fact or a candidate-gap marker, writes the Baseline header into intent.md, self-checks with check.py --intent-only, returns the one-line digest.",
    "current_model": "sonnet",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "medium",
    "format_precision": "high",
    "context_volume": "medium",
    "exploration_breadth": "medium",
    "blast_radius": "medium",
    "downstream_verification": "mechanical (digests.py validate analyst intent --require-tools; check.py --intent-only self-check and gate — shape and baseline only, never fact truth)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": "1 (+1 per --repair intent re-scout)",
    "recommended_model_step": "economy",
    "recommended_effort": "medium",
    "rationale": "Analysis inside a fixed method with one real judgement (the fact-versus-decision sort): medium. Kept one step cheaper under heuristic 3 as a stated deviation from heuristic 2: every high-precision surface is mechanically validated and a failure is a free re-spawn, the teeth that let D-016 tier the task-breaker down; the class is D-012's 'researcher'. Effort medium is the target but only effort: low is acted on, and low would sharpen the silent risk (a gap mis-sorted as handled; a wrong fact riding into spec-design as INTENT SEED).",
    "confidence": "medium",
    "evidence": [
      "skills/spec-define/protocol/lenses.md:26-30 — \"Probe those areas only: grep/read (`rg`) the codebase for each …; paste evidence verbatim. For each area record: what exists, what's PARTIAL (the precise missing piece), and the constraints that bind the idea\"",
      "skills/spec-define/protocol/lenses.md:31-33 — \"Sort every gap: where the repo itself answers \"already handled\" it is a grounded fact — never a question; a genuine judgment call the idea leaves open is a candidate gap for the session's grill.\"",
      "skills/spec-define/agents/analyst.md:97 — \"- No recommendations, no solutioning — status and evidence only\"",
      "skills/spec-define/decisions/023-optional-external-skills-and-their-fallbacks.md:8-13 — \"This package carries only the intent lens section (`protocol/lenses.md`) and its span spawns the intent node alone … The research lens is spec-design's, so the line never runs from this skill.\"",
      "skills/spec-design/decisions/065-intent-seeds-the-first-grounding.md:18-20 — \"the tech lens takes intent evidence verbatim for an item whose cited file is unchanged and re-runs that item's verify command instead of re-grepping\"",
      "skills/spec-design/decisions/016-round-one-cheap-tier.md:29-31 — \"The instruction-following argument for the flagship tier was strongest before those mechanical teeth existed; they now exist.\""
    ]
  }
]
```

## 5. Pinning surface for this skill

**Source of truth**
- `D/agents/analyst.md:13` — `model: sonnet` (the only model line in the skill); `:14` — the tools line. No `effort:` line exists.

**Byte-identity constraints (the decisive one)**
- `D/agents/analyst.md` is byte-identical with `skills/spec-design/agents/analyst.md` (`cmp` verified); `tools/tests/test_parity.py:40-41` lists it under both skills and `ArchetypeParityTests::test_shared_briefs_identical_across_the_trio` (`:58`) fails on any divergence, as does `test_each_skill_ships_only_its_span_archetypes` (`:50`). Edit both (or the master and replicate). Consequence: the `model:` line is per **archetype**, so it governs the intent, research and constitution lenses at once, and both skills — a spec-define-only or intent-only step is impossible without splitting the twins, which `D/decisions/023:18-22` exists to prevent. A lens-specific step would have to ride the payload instead (the way the round-4 fix payload carries a `Model:` line, `skills/spec-build/decisions/052-model-step-replaces-the-model-tier.md:18-21`).
- `D/scripts/digests.py` ships byte-identical across six skills (`tools/tests/test_parity.py:96-113`); it holds the intent grammar (`:127-130`) and `REQUIRED_TOOLS["analyst"]` (`:178-180`). Not a model pin, but the mechanical backstop the recommendation leans on — any change to it is a spec-design-master edit.

**Tests that fail if the analyst's model or effort line changes**
- `tools/tests/test_omp_defs.py:98-102` — `ModelTierTests::test_tiered_set_matches_decisions_012_and_016` pins the non-`inherit` set to exactly `{"spec-analyst", "spec-developer"}`: moving the analyst to `inherit` fails it.
- `tools/tests/test_omp_defs.py:104-110` — `test_model_alias_is_quoted` does `next(l for l in fm_lines("analyst") if l.startswith("model:"))` and asserts `'model: "@smol"'`: no model line → `StopIteration`.
- `tools/tests/test_omp_defs.py:117-125` — `test_thinking_level_unaffected_by_model_tier` asserts no `thinking-level` line for the analyst (comment `:122`: "no archetype carries `effort:`"): adding `effort: low` fails it.
- `D/tests/test_digests.py:199-202` — `BriefGrammarTests::test_the_documented_grammar_is_the_schema` reads the intent digest grammar out of `D/protocol/lenses.md`; `D/tests/test_intent_flow.py:166-192` pins the emitted payload (role analyst, node intent, carried lens, the idea verbatim from § Problem). Unaffected by a model change; they pin the lens text a split would disturb.

**Generators and generated surfaces**
- `tools/omp-defs.py:129-130` — any non-`inherit` `model:` becomes `model: "@smol"`: there is no frontier token, and a stronger-step token would be ported to the cheapest tier. `:136-137` — only `effort: low` is acted on (`thinking-level: low`); `medium` and `high` are dropped.
- `tools/agent-defs.py:26-29` — Droid defs force `model: inherit ALWAYS`: **on Droid the analyst's `sonnet` is silently dropped and the spawn runs at the session model** (`HARNESS-FACTS.md:36`). `:17-19, 44-46` — opencode and Kilo omit `model`: same effect. So the economy decision is honored only where a harness reads Claude-style frontmatter natively (Claude Code, agy — `tools/agent-defs.py:47-49`) and as `@smol` on omp (`HARNESS-FACTS.md:34`; whether `@smol` resolves to an acceptable model is an open assumption, `:63`). Whether zcode honors `model: sonnet` on a registered agent is not recorded in HARNESS-FACTS (unverified).
- `tools/agent-defs.py:139` — `effort` is parsed; none of the documented outputs emits it (inference from the docstring, `:12-55`).
- Root `agents/analyst.md` — the committed agy persona, byte-verbatim copy regenerated by `tools/agent-defs.py` (`:50-55`); `python3 tools/drift-check.py`'s personas probe fails on a stale copy (`tools/drift-check.py:262-290`). Regenerate; never hand-edit.
- `plugin.json` / `marketplace.json` — not affected (`tools/plugin-manifest.py:49`).

**Rubric, glossary and kit rules**
- `rubrics/skills-and-agents-review-rubric.md:134-137` (G6), `tools/grade.py:70-77` — `sonnet` is the one exempt alias; provider names are defects.
- `GLOSSARY.md:45-46` — `**Effort**` is the *effort tier*; a model's strength is a *model step* ("never a model id"). Any new ADR must say which "effort" it means: a brief's `effort:` key would be a third thing.
- `HARNESS-FACTS.md:85` — the ledger's `model` field is the brief's line, never the resolved model; "no harness surface reports the model it resolved for a spawn back to the kit".

**ADRs that bound the decision (append-only — a change is a new D-027)**
- `D/decisions/020` (the intent span ships this one archetype), `023` (research lens never spawned; twins identical), `024` / `025` / `026` (digest validation, the tools report, failed-spawn versus fix round — the mechanical self-correction), `009` (grilling; "a scoped surveyor probe"), `018` / `019` (the human gate and its channel), `021` (the Effort header is an effort tier), `022` (the cost of an unasked question). Kit-level: spec-design D-012:38-50 (the surveyor / researcher taxonomy the `sonnet` line descends from), D-016:20-29 (mechanical teeth justify a tier-down), D-056:15-18 (the Type header and where the bugfix deltas live), D-065:18-20, 36-37 (intent evidence carried into the first grounding), spec-build D-052 (the "model step" vocabulary).

**Evidence base (what any decision can rest on)**
- The analyst's spawn is the one spawn in either skill that reaches a ledger: `graph.py --emit-spawns --harness <name>` writes a `wave` row with `model=brief_model(item)` (`D/scripts/graph.py:1964-1970`; `brief_model` reads the brief's frontmatter, `:1560-1565`). A scorecard can therefore count analyst spawns per requested model — but no quality rate attaches to an analyst digest (no fix rounds, no BLOCK), so "economy versus standard" needs a paired run scored on: facts a later tech re-ground corrected, gaps mis-sorted, digest re-spawns.
- Recorded evals do not exercise the spawn: no result under `D/evals/results/` names an analyst or `spec-analyst` (grep), and `D/observations/open-items.md:11-13` concedes "no real-repo intake run is recorded yet". The `sonnet` line has no recorded run behind it in either direction.
- Telemetry records one event (`intake_refusal`, `D/scripts/graph.py:3483`); nothing about spawns or models.

**Harness notes**
- omp: `sonnet` → `model: "@smol"`, `tools:` mapped (`Skill`, `WebFetch` dropped — `tools/omp-defs.py:21-24`); a spawned subagent's reachable surface is narrower than its frontmatter (`HARNESS-FACTS.md:35`), hence the `tools:` report and exit 3.
- Droid, opencode, Kilo: the model line is dropped (above); on Droid the step would have to ride the Task call's `complexity`, which neither `D/SKILL.md` nor the brief names.
- `--native-agents` payloads omit the brief body (`D/scripts/graph.py:1728-1734`): on a harness that registers `spec-analyst`, the registered def *is* the model carrier, so the brief's line applies exactly there and nowhere else.
