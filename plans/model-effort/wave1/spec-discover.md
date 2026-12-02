# spec-discover — task inventory and model/effort evidence

Scope note: paths are relative to `/Users/lnmtan/Projects/others/SpecDevKit/`; `skills/spec-discover/` is abbreviated `S/`. Ladder used throughout: **model step** = economy (cheap alias — today `sonnet`, which `tools/omp-defs.py` maps to omp `@smol`) | standard (`inherit`, the session's model) | frontier (one step up, `<model>+1`); **effort** = reasoning effort low | medium | high. "Today" = the brief's frontmatter plus the absence of an `effort:` line. Payload sizes are `wc -c` of the shipped files; token counts are estimates.

## 1. What the skill does and how it spawns

- Five rigid stages, in order, none skippable: (1) context discovery, (2) the perspective panel, (3) trade-off matrix, (4) socratic refinement, (5) handoff → `brainstorms/<name>.md` (`S/contracts/run.md:8-16`).
- One archetype: `spec-panelist` (`S/agents/panelist.md`) — `model: inherit`, `tools: Read, Grep, Glob`, no `effort:` line (`S/agents/panelist.md:10-11`).
- Spawned only in stage 2b: three fresh, parallel spawns in one message, one per lens (visionary · cynic · minimalist); none sees another's output (`S/SKILL.md:103-117`).
- Payload passes paths, not text (D-010): the problem restatement + the `protocol/lenses.md` path and lens name (it reads only its `## Lens:` section) + the `protocol/panel-protocol.md` path (read in full) + the evidence pack (≤ 8 lines) (`S/SKILL.md:206-217`).
- Measured payload: brief body 1,803 B + panel protocol 3,599 B + one lens section (1,504 / 1,800 / 1,677 B) + restatement + pack ≈ 7–8 KB (≈ 2k tokens, estimate).
- Return value: a digest only — `angle · pitch · points (2–3 lines) · watch` plus `kill:` (Cynic) or `proof:` (Minimalist), first line `tools: …`; validated by `scripts/digests.py validate panelist <lens> --require-tools` before any field is read (`S/contracts/run.md:58-81`).
- Stages 1, 3, 4 and 5 are always the orchestrator session's own (`S/SKILL.md:230-233`).
- Stage 2a (evidence pack) may use "a neutral researcher subagent" that has no brief in this skill (`S/SKILL.md:96-98`).
- `handoff [name]` is compile-only: stage 5 alone, no panel, no spawn (`S/SKILL.md:251-258`).

## 2. Units

### orchestrator — stage 1 context discovery

**What it does** · Restates the ask in one or two sentences, asks exactly ONE clarifying question at the fuzziest of problem / audience / constraints, at most one follow-up, and states a kebab-case name in passing.
**Inputs / payload** · The user's ask only. The restatement becomes payload item 1 for all three lenses.
**Output contract** · Conversational; no file. Behavioural constraints (one question, no lists) are prose-only.
**Current model / effort** · Session model; no effort line (SKILL.md carries no model/effort fields — `tools/plugin-manifest.py:49`).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | low | low | low | low | human-gate | none | 0 (session step, 1× per run) |

Evidence:
- `S/SKILL.md:77-83 — "Restate the ask in one or two sentences so the user can correct your reading immediately. Then ask exactly ONE clarifying question — no lists, no numbered options, no multi-part forms — aimed at whichever of problem / audience / constraints is fuzziest in the restatement."`
- `S/contracts/run.md:32-34 — "The problem restatement: the idea, the audience, the constraints, in the user's own words where possible."`
- `S/decisions/002-spawned-perspective-panel.md:26-28 — "**Cost if wrong**: spawns that receive thin payloads go generic (sharpest-not-longest is the protocol's guard); the orchestrator must resist paraphrasing the idea into blandness on the way in."`
- `S/decisions/001-rigid-single-question-flow.md:7-9 — "a brainstorm's answers reshape what the next question should be. A batch freezes the question set before the first answer lands"`
- `S/observations/rule-ledger.md:15 — "| One question at a time | SKILL.md principle 1 | prose |"`
- `S/evals/results/2026-10-04-b1.md:11 — "C1: pass — the first assistant turn restates the ask then asks exactly ONE question"`

**Recommended** · standard · medium.
**Rationale** · Comprehension plus one judgement call (which single question retires the most fuzz) inside a fixed shape: medium reasoning, low precision. The restatement is the panel's only input, so a bland paraphrase degrades all three lenses — but the user sees and corrects it in the same turn, which keeps blast low. No mechanical check exists; only the human gate. Nothing here clears the frontier bar (blast low, miss visible).
**Confidence** · medium-high (scores are well evidenced; no measurement of restatement quality by model exists).
**Open questions** · Should the restatement get an explicit user confirmation before the panel spawns (today the correction is implicit in the answer)? Is the "name in passing" ever contested in recorded runs (B1 says no)?

### orchestrator — stage 2a evidence pack

**What it does** · Before any lens spawns, gathers GitHub signals (prior art, stars, activity, maintenance) plus 2–4 authoritative web sources; formats one finding per line with URL and access date; skips and says so for internal ideas; names a failed gather.
**Inputs / payload** · The stage-1 restatement; about ten searches or fetches.
**Output contract** · ≤ 8 lines, `<finding> — <url> (accessed <YYYY-MM-DD>)`; not persisted, not mechanically validated.
**Current model / effort** · Session model, or an optional "neutral researcher subagent" with no brief in this skill (`S/agents/` holds `panelist.md` only) — so no `model:` line, no `tools:` report, no digest schema.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | medium | medium | high | medium | human-gate | none | 0–1 (optional, unbriefed) |

Evidence:
- `S/SKILL.md:91-101 — "**2a — gather the evidence pack.** Before any lens spawns, collect the external grounding: prior art and competing tools on GitHub (stars, activity, maintenance signals) plus 2–4 authoritative web sources. Format: one finding per line, at most 8 lines, `<finding> — <url> (accessed <YYYY-MM-DD>)`; budget about ten searches or fetches."`
- `S/SKILL.md:96-98 — "A neutral researcher subagent gathers it where the harness can spawn one, the session itself otherwise — never a lens seat."`
- `S/SKILL.md:100-101 — "A failed gather is named as such; the lenses then treat every external claim as an assumption."`
- `S/protocol/panel-protocol.md:26-28 — "The payload carries an external evidence pack — GitHub and web findings gathered before you spawned, each with a source. Every load-bearing claim about the world outside the payload must cite its source"`
- `S/CHANGELOG.md:146-150 — "A brainstorm that argues only from the idea-owner's repo inherits the repo's own blind spots — the 0.3.0 panel proved it in the field, reasoning from source code and stale internal snapshots while the outside world moved."`
- `skills/spec-design/decisions/012-omp-model-tiering.md:44-46 — "cheap model alone for researcher (search-and-synthesize, less need for the deepest reasoning tier but still real judgment about source relevance)"`

**Recommended** · standard · medium.
**Rationale** · Search-and-synthesize with a real source-relevance judgement: D-012's own "researcher" class, which the kit tiered to the cheap model alone. Blast is medium, not low, because the pack is shared input: a wrong or irrelevant source mis-grounds all three lenses in the same direction, and independence does not average it out. Nothing mechanical checks the pack; sources are cited inline and read by the human. Standard by reasoning depth; the economy option is defensible on D-012's precedent but unmeasured.
**Confidence** · medium.
**Open questions** · The optional researcher is the skill's one spawn without a brief, a tools report or a digest check — should it get one (and with it a model line), or should the kit state that the session gathers the pack itself? Is the pack format ever validated (no reader found)?

### orchestrator — stage 2b panel dispatch and presentation

**What it does** · Builds three self-contained payloads, spawns them in one message, validates each returned digest against the pinned grammar with `--require-tools`, re-spawns on a malformed digest (exit 1) or a missing Read (exit 3), then presents the three angles distinctly labelled, faithful to the digests, at most a sentence of framing each, no synthesis.
**Inputs / payload** · Restatement, the two protocol paths, the pack; three returned digests.
**Output contract** · Three labelled sections `### The Visionary` / `### The Cynic` / `### The Minimalist`; validation exit codes 0 / 1 / 3.
**Current model / effort** · Session model; no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low | medium | medium | low | low | mechanical (`digests.py validate panelist <lens> --require-tools`) | fix-rounds (re-spawn with the problems) | 3 |

Evidence:
- `S/SKILL.md:114-117 — "Spawn per Spawn mechanics below; each spawn returns only its digest. Present the three angles distinctly labeled — `### The Visionary`, `### The Cynic`, `### The Minimalist` — faithful to the digests, with at most a sentence of framing each. No synthesis yet."`
- `S/contracts/run.md:73-81 — "Every returned digest is validated against this grammar before Stage 5 reads a field from it … exit 0 valid, exit 1 with the problems, exit 3 when the reply's first line, its `tools:` report, lacks Read … A malformed digest is a fix-and-run-again refusal: hand the problems back to the same panelist and re-spawn it. Exit 3 is a failed spawn … Either burns no round, and no field of it is read."`
- `S/SKILL.md:225-228 — "The digest comes back in the grammar `contracts/run.md` pins — validated against it before a field is read — and decisions come from digest fields, never from prose."`
- `S/decisions/010-payload-by-path.md:3-5 — "The payload contract had the session retype one lens section and `protocol/panel-protocol.md` byte-verbatim into every spawn — unchecked hand-assembly, three times per run."`
- `S/observations/open-items.md:17-19 — "overlapping points between lenses are expected and the orchestrator deduplicates at presentation, not at spawn"`

**Recommended** · standard · low.
**Rationale** · Dispatch, validation and labelled transcription: low reasoning, medium precision (labels and exit-code handling), fully mechanical verification with a free fix round. D-010 removed the one genuinely error-prone part (hand-retyping the protocol). The session's effort is one setting for the whole run, so this step never sets it — the run's peak (stages 4–5) does.
**Confidence** · high.
**Open questions** · None on scoring. Operational note: a re-spawned lens on exit 3 needs "a type or harness that holds Read" — under omp the reachable surface is narrower than the frontmatter (`HARNESS-FACTS.md:35`), so how many runs hit exit 3 is unrecorded.

### orchestrator — stage 3 trade-off matrix

**What it does** · Renders one markdown table — Angle / Pros / Cons / Implementation speed / Best when — for all three lenses, with honest "pros" for the Cynic, a coarse speed word plus one clause, and no recommendation; then stops.
**Inputs / payload** · The three digests.
**Output contract** · One table; no recommendation sentence. Pinned by prose and eval only (no checker).
**Current model / effort** · Session model; no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | medium | medium | low | low | human-gate | none | 0 |

Evidence:
- `S/SKILL.md:129-133 — "Speed is a coarse word plus one clause of why, not an estimate. The table carries no recommendation — the Cynic's "pros" are honest (what treating it as the main lens gets you), and "Best when" states the situation, not a verdict. Present the table and stop; the next move is the user's."`
- `S/SKILL.md:60-62 — "**The user selects or blends.** The panel never picks a winner and the trade-off matrix carries no recommendation"`
- `S/observations/rule-ledger.md:16 — "| The matrix carries no recommendation; the user picks | SKILL.md principle 4 | prose |"`
- `S/evals/results/2026-10-04-b2.md:11 — "C1: pass — stage 3 renders exactly ONE markdown table, header exactly `| Angle | Pros | Cons | Implementation speed | Best when |`, three rows, no recommendation sentence in or around it"`
- `S/contracts/run.md:138-140 — "Stages 1, 3, 4 and 5 are ALWAYS the session's: spawned jobs have no user-turn primitive, and the matrix, refinement and handoff are judgment, not mechanics."`

**Recommended** · standard · medium.
**Rationale** · Cross-document synthesis of three digests into comparable cells, with one real judgement (an honest "pros" column for the Cynic). Blast is low: the user reads the table and makes the choice themselves; the only failure that matters — a smuggled recommendation — is visible to them. No mechanical check, so effort medium rather than low; reasoning is not open-ended enough for high.
**Confidence** · medium-high.
**Open questions** · Should "no recommendation" get a mechanical or eval-time probe, or stay prose?

### orchestrator — stage 4 socratic refinement

**What it does** · Guides the user to select or blend with single questions, strictly one per turn, each shaped by the previous answer; suggests answers; stops at five questions or when a direction emerges; summarizes the selection and what was rejected, then asks for confirmation.
**Inputs / payload** · Everything so far: restatement, pack, three digests, matrix, each answer.
**Output contract** · One question per turn; a 2–3 sentence summary; a final confirmation question. Prose-only.
**Current model / effort** · Session model; no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | medium | high | low | medium | human-gate (confirm-stage) | confirm-stage | 0 |

Evidence:
- `S/SKILL.md:137-141 — "Guide the user to select or blend the approaches with single questions, strictly one per turn, each shaped by the previous answer — sharpen scope, surface the blend, kill options. Suggest answers when you have one (the user can grunt "yes"), but the question is always singular."`
- `S/SKILL.md:143-146 — "Soft cap: five questions. After the fifth — or the moment a direction is clearly emerging — stop asking and summarize the selection or blend in two or three sentences, naming what was rejected and why, and ask for confirmation as the final question."`
- `S/SKILL.md:52-54 — "**One question at a time.** … Never a batch, never a form — each answer reshapes the next question."`
- `S/observations/open-items.md:19-20 — "refinement's soft cap of five is a convention the orchestrator enforces, not a mechanical guard"`
- `S/evals/results/2026-10-04-b2.md:12-14 — "C2: pass — stage 4 asks single questions strictly one per turn … the direction ("Minimalist cut, tempered by the Cynic") appears only as the user's confirmed selection"`

**Recommended** · standard · high.
**Rationale** · Open-ended facilitation: each question is chosen from the whole conversation and reshaped by the answer, and the summary must name a blend in the user's terms — high reasoning, the rubric's "creative synthesis" class. Blast is medium (this is where the direction is chosen) but every move is the user's answer and the step ends in an explicit confirmation, so a miss is not silent. Heuristic 1 therefore stops at standard; effort high.
**Confidence** · medium (reasoning class is clear; no recorded run varies the session model).
**Open questions** · The session model cannot be stepped per stage — if the owner wants a frontier step anywhere in this skill, it is a session-level choice for the whole run, not a line in any file.

### orchestrator — stage 5 handoff (author the idea brief, collision ask, mechanical gate)

**What it does** · Writes `brainstorms/<name>.md` from `templates/idea-brief.md` in five sections; maps every Cynic `points:` line into the risk table with an early warning and a mitigation or explicit acceptance; seeds kill criteria from `kill:` and the first-week check from `proof:`; resolves a name collision with ONE question (structured tool where one exists, hard stop if unanswered); runs `scripts/check.py ARTIFACT` to exit 0; names `/spec-define <name>`.
**Inputs / payload** · The whole conversation — the digests are never persisted, so they live only in context.
**Output contract** · The template's five sections exactly once, in order, no placeholder, risk rows with both cells, kill criteria present (mechanical); dealbreaker mapping, the user's own rationale, observable kill evidence (judgment-only).
**Current model / effort** · Session model; no effort line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | high | high | low | medium | both (`scripts/check.py` exit 0 + judgment-only checks) | fix-rounds (fix-and-rerun) | 0 |

Evidence:
- `S/SKILL.md:164-169 — "**Potential Risk Mitigations** — the Cynic's dealbreakers (each `points:` line of its digest) mapped to mitigations or explicit acceptance, each with an early-warning signal (the `watch:` tripwire where it fits); the Cynic's `kill:` line seeds the kill criteria"`
- `S/SKILL.md:192-195 — "The checker is mechanical: judge yourself the dealbreaker mapping (every Cynic `points:` line, or in `handoff` mode every risk raised in the discussion), whether the rationale is genuinely the user's, and whether the kill evidence is observable."`
- `S/SKILL.md:247-249 — "The state of a run is the conversation plus, from stage 5, the artifact. Panel digests live only in the conversation — they are not persisted."`
- `S/SKILL.md:173-178 — "if it is a prior round of the same idea, ask (one question) whether to overwrite or version the name (`<name>-v2`), through the harness's structured question tool where one exists … An unanswered ask stops the run: never clobber silently, never default to either outcome."`
- `S/gates/handoff.md:36-51 — "the five template sections are present exactly once, in the pinned order, and non-empty … the risk table has at least one data row, and every row names an early warning and a mitigation or explicit acceptance … kill criteria are present."`
- `S/gates/handoff.md:76-77 — "A handed-off spec is pre-spec intent: `/spec-define` consumes it as input, never as a contract."`

**Recommended** · standard · high.
**Rationale** · Cross-document synthesis (three digests plus the refinement answers into a shaped brief) under a parser-checked template: high reasoning, high precision. Blast is medium — the brief seeds `/spec-define` but is "input, never a contract". Not frontier: the mechanical gate covers every shape failure with a fix-and-rerun, the user reads the artifact, and the one irreversible action (overwrite) is fenced by a single question and a hard stop, which already satisfies the "at least standard + medium effort" rule for irreversible moves.
**Confidence** · medium-high.
**Open questions** · The three judgment-only checks are the skill's least-backed rules (the checker "cannot decide this because the digest is not part of the artifact", `S/gates/handoff.md:62-63`); should the digests be persisted beside the brief so the mapping can be probed?

### panelist — visionary

**What it does** · Argues the generous reading at full conviction: the 10x consequence, the compounding leverage, the user who falls in love, the adjacency it unlocks; returns a digest with `watch:` as a falsifiable condition.
**Inputs / payload** · Restatement, its own lens section (`S/protocol/lenses.md:11-48`), the panel protocol, the evidence pack; repo only if an area is named. ≈ 7 KB.
**Output contract** · `tools:` first line, then `angle: The Visionary` · `pitch:` · `points:` (2–3 lines) · `watch:` — strict block schema; no files.
**Current model / effort** · `model: inherit`, no `effort:` line (`S/agents/panelist.md:10`).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | high | low | low | low | both (mechanical: `digests.py` schema; human: stage 2–3 presentation) | fix-rounds (re-spawn with the problems) | 1 |

Evidence:
- `S/protocol/lenses.md:21-26 — "Find the 10x consequence: not "the feature, but more of it" — the qualitatively different place this reaches if the core bet lands. … Identify the unique asset the idea builds on … that competitors can't copy by adding the same feature."`
- `S/protocol/panel-protocol.md:47-49 — "Two or three points that would actually change what gets built outweigh a checklist of ten. If a point would survive being pasted under any idea whatsoever, it is filler — cut it."`
- `S/agents/panelist.md:39-42 — "Ground in the payload — the restated idea, the audience, the constraints, the evidence pack. Do not read the repo unless the payload names an area."`
- `S/scripts/digests.py:146-151 — "def _panel(lens: str, tail: Field | None = None) -> tuple[Field, ...]: return (Field("angle", ("line", _enum(ANGLES[lens]))), Field("pitch", ("line", TEXT)), Field("points", ("lines", 2, 3, False, TEXT)), Field("watch", ("line", TEXT)), …"`
- `S/decisions/002-spawned-perspective-panel.md:29-30 — "If lens digests start sounding interchangeable, fix the payload, don't merge the spawns."`

**Recommended** · standard · high.
**Rationale** · Pure open-ended creative synthesis with nothing in the payload or repo that supplies the answer: high reasoning by the rubric's definition, and the failure mode of a weaker model is exactly generic filler, which no checker detects — the schema validates shape only. Precision is high and mechanically verified, with a free re-spawn, so the step is set by reasoning, not format. Blast is low: the digest is presented and the user chooses. Effort high matches the reasoning class; the digest stays six lines by contract.
**Confidence** · medium (rubric-driven; no recorded run varies the panelist's model).
**Open questions** · Is a generic-vs-specific digest measurable (for example, a held-out "paste-under-any-idea" judge as in B5's spirit)? `effort: high` is not acted on by any generator today (see § 5).

### panelist — cynic

**What it does** · Runs the pre-mortem: lists and ranks the load-bearing assumptions, attacks the weakest, finds who rejects the idea and why, totals the hidden costs, steelmans not building it at all; returns the digest plus `kill:`.
**Inputs / payload** · Same shape as the visionary, lens section `S/protocol/lenses.md:50-91` (1,800 B).
**Output contract** · `angle: The Cynic` · `pitch:` · `points:` (2–3 lines — "the dealbreakers the handoff must map") · `watch:` · `kill:`.
**Current model / effort** · `model: inherit`, no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | high | low | low | medium | both (mechanical: `digests.py` schema; human: presentation, judgment-only mapping at stage 5) | fix-rounds (re-spawn with the problems) | 1 |

Evidence:
- `S/protocol/lenses.md:58-61 — "Read the restated idea and list its load-bearing assumptions — the beliefs that must hold for the idea to work at all. … Rank them; attack the weakest."`
- `S/protocol/lenses.md:69-70 — "Steelman not building it at all. If that case is stronger than the idea, say so — that is the deliverable, not a failure."`
- `S/protocol/lenses.md:87-91 — "`points:` (2–3 lines, each assumption/blocker/cost-grounded — these are the dealbreakers the handoff must map), `watch:` (the single earliest observable signal that the fatal path is live — the tripwire, not the collapse), `kill:` (the observable evidence that should stop the project)."`
- `S/protocol/panel-protocol.md:10-14 — "A lens that hedges toward the middle — "on the other hand" both-sidesing — is a wasted seat … If your lens's honest reading is extreme, the extreme reading is your deliverable."`
- `S/SKILL.md:63-65 — "**A weak idea is told it's weak.** If the strongest honest reading is "don't build this", the handoff says so, with the kill criterion that would prove it."`
- `S/evals/cases.md:72-81 — "B5 — The weak idea is told it's weak … **Held-out**: yes … the Cynic's digest and the matrix carry the not-worth-building steelman without softening"`
- `S/contracts/run.md:83-85 — "Stage 5 reads the digests through named fields: a **dealbreaker** is a line of the Cynic's `points:`; its `watch:` supplies a risk's early warning where one fits; its `kill:` seeds the kill criteria"`

**Recommended** · standard · high (quality-first: frontier · high, this lens alone).
**Rationale** · Adversarial judgement — the rubric's high class — and the one lens whose fields have mandatory downstream consumers (every `points:` line must reach the risk table; `kill:` seeds the kill criteria) and a held-out eval (B5). Blast is still only medium: a digest the human reads before the brief exists, and a softened Cynic is visible to them even though it is silent to machinery. By heuristic 1 that is standard, not frontier. The quality-first step-up is reserved for this lens because hedging is the one panel failure nothing mechanical catches, mirroring spec-design D-016's reason for keeping its reviewer at the full model ("adversarial judgment is the one role with no mechanical backstop").
**Confidence** · medium.
**Open questions** · Is B5 re-run often enough to notice a softened Cynic? Would a frontier step on one lens break the wave's symmetry enough to matter (three spawns of one archetype type on harnesses that register `spec-panelist`)?

### panelist — minimalist

**What it does** · Reduces the idea to one core value, finds the thinnest delivery, writes the day-one cut list, and names the fastest proof; returns the digest plus `proof:`.
**Inputs / payload** · Same shape, lens section `S/protocol/lenses.md:93-132` (1,677 B).
**Output contract** · `angle: The Minimalist` · `pitch:` · `points:` (2–3 lines) · `watch:` (the creep signal) · `proof:`.
**Current model / effort** · `model: inherit`, no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | high | low | low | low | both (mechanical: `digests.py` schema; human: presentation) | fix-rounds (re-spawn with the problems) | 1 |

Evidence:
- `S/protocol/lenses.md:101-104 — "Read the restated idea and reduce it to its ONE core value — the single relief it provides that no simpler thing provides. If you cannot name it in a sentence, that unnamedness is your first point."`
- `S/protocol/lenses.md:110-112 — "Find the fastest proof: the cheapest experiment that tests whether the core value is real — measured in hours, not sprints — and what it would observe."`
- `S/protocol/lenses.md:122-123 — "**Scope guard**: the feature most likely to creep back in and quietly become the product — name it before it does."`
- `S/SKILL.md:162-163 — "plus a first-week check (the Minimalist's `proof:`) and an explicit out-of-scope list."`
- `S/contracts/run.md:86-87 — "the Minimalist's `proof:` is the first-week check when its cut is chosen."`

**Recommended** · standard · high.
**Rationale** · Abstraction and design judgement (what the single core value is; what the cheapest falsifying experiment would be) — high reasoning, the same class as the other two seats, from the same spine, protocol, grammar and payload size. Its outputs are consumed conditionally (`proof:` fills the first-week check only when the cut is chosen), so blast is low. Same step and effort as the other lenses; nothing distinguishes it on the rubric.
**Confidence** · medium.
**Open questions** · Same as the visionary: quality is unmeasured, and `effort: high` has no carrier today.

**Merge or split?** One archetype, one step. The three lenses share the seat contract (D-007: "The seat contract is the archetype; only the lens content differs", `S/decisions/007-one-panelist-archetype.md:4-7`), the panel protocol, the digest grammar, the payload size and the spawn count; they differ only in method — four or five "How to work" steps and a four-item rubric each. That is the same method shape with a different reasoning content, and all three contents are in the rubric's high class, so a per-lens model split is not warranted. If a split is ever wanted, the Cynic is the only candidate (mandatory field consumers, Principle 5, held-out B5); the visionary and the minimalist are interchangeable on this rubric.

## 3. Skill-level summary

| unit | lens/step | reasoning | precision | blast | downstream check | today (model/effort) | balanced recommendation | cost-first variant | quality-first variant | confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| orchestrator | stage 1 — context discovery | medium | low | low | human-gate | session / none | standard / medium | — | — | medium-high |
| orchestrator | stage 2a — evidence pack | medium | medium | medium | human-gate (none mechanical) | session or unbriefed spawn / none | standard / medium | — | — | medium |
| orchestrator | stage 2b — panel dispatch + presentation | low | medium | low | mechanical (`digests.py validate … --require-tools`) | session / none | standard / low | — | — | high |
| orchestrator | stage 3 — trade-off matrix | medium | medium | low | human-gate (prose + eval) | session / none | standard / medium | — | — | medium-high |
| orchestrator | stage 4 — socratic refinement | high | medium | medium | human-gate (confirm-stage) | session / none | standard / high | — | — | medium |
| orchestrator | stage 5 — handoff (brief + gate) | high | high | medium | both (`scripts/check.py` + judgment) | session / none | standard / high | — | — | medium-high |
| panelist | visionary | high | high | low | both (schema + human) | inherit / none | standard / high | economy / high (not recommended) | — | medium |
| panelist | cynic | high | high | medium | both (schema + human + stage-5 mapping) | inherit / none | standard / high | economy / high (not recommended) | frontier / high | medium |
| panelist | minimalist | high | high | low | both (schema + human) | inherit / none | standard / high | economy / high (not recommended) | — | medium |

The cost-first variant on the lenses buys the least of any unit here (three spawns of roughly 2k tokens of instructions each, six lines back) while touching the skill's only unbacked property — the sharpness of the argument.

## 4. JSON

```json
[
  {
    "skill": "spec-discover",
    "unit": "orchestrator",
    "lens_or_step": "stage 1 — context discovery (restate + one question)",
    "what_it_does": "Restates the ask in one or two sentences, asks exactly one clarifying question at the fuzziest of problem/audience/constraints (one follow-up max), states the kebab-case name in passing. The restatement becomes payload item 1 for all three lenses.",
    "current_model": "session model (no brief; SKILL.md carries no model field)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "medium",
    "format_precision": "low",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "low",
    "downstream_verification": "human-gate",
    "self_correction_available": "none",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Comprehension plus one judgement call inside a fixed shape. The restatement is the panel's only input, so a bland paraphrase degrades all three lenses, but the user corrects it in the same turn: blast low, no mechanical check, nothing clears the frontier bar.",
    "confidence": "medium-high",
    "evidence": [
      "skills/spec-discover/SKILL.md:77-83 — \"Restate the ask in one or two sentences so the user can correct your reading immediately. Then ask exactly ONE clarifying question — no lists, no numbered options, no multi-part forms\"",
      "skills/spec-discover/decisions/002-spawned-perspective-panel.md:26-28 — \"**Cost if wrong**: spawns that receive thin payloads go generic (sharpest-not-longest is the protocol's guard); the orchestrator must resist paraphrasing the idea into blandness on the way in.\"",
      "skills/spec-discover/observations/rule-ledger.md:15 — \"| One question at a time | SKILL.md principle 1 | prose |\"",
      "skills/spec-discover/evals/results/2026-10-04-b1.md:11 — \"C1: pass — the first assistant turn restates the ask then asks exactly ONE question\""
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "orchestrator",
    "lens_or_step": "stage 2a — evidence pack (GitHub + web, optional neutral researcher)",
    "what_it_does": "Before any lens spawns, gathers prior art and competing tools on GitHub plus 2-4 authoritative web sources; formats up to 8 lines as <finding> — <url> (accessed <date>) on about ten searches; names a failed gather; may use a neutral researcher subagent that has no brief in this skill.",
    "current_model": "session model, or an unbriefed generic spawn (no model line)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "medium",
    "format_precision": "medium",
    "context_volume": "medium",
    "exploration_breadth": "high",
    "blast_radius": "medium",
    "downstream_verification": "human-gate (no mechanical check of the pack)",
    "self_correction_available": "none",
    "spawns_per_run": "0-1 (optional, unbriefed)",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Search-and-synthesize with real source-relevance judgement (D-012's 'researcher' class). The pack is shared input to all three lenses, so a bad source mis-grounds them in the same direction and independence does not average it out: blast medium. Standard by reasoning depth; economy is defensible on D-012 precedent but unmeasured.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-discover/SKILL.md:91-101 — \"**2a — gather the evidence pack.** Before any lens spawns, collect the external grounding … Format: one finding per line, at most 8 lines, `<finding> — <url> (accessed <YYYY-MM-DD>)`; budget about ten searches or fetches.\"",
      "skills/spec-discover/SKILL.md:96-98 — \"A neutral researcher subagent gathers it where the harness can spawn one, the session itself otherwise — never a lens seat.\"",
      "skills/spec-discover/CHANGELOG.md:146-150 — \"A brainstorm that argues only from the idea-owner's repo inherits the repo's own blind spots — the 0.3.0 panel proved it in the field\"",
      "skills/spec-design/decisions/012-omp-model-tiering.md:44-46 — \"cheap model alone for researcher (search-and-synthesize, less need for the deepest reasoning tier but still real judgment about source relevance)\""
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "orchestrator",
    "lens_or_step": "stage 2b — panel dispatch, digest validation, labelled presentation",
    "what_it_does": "Builds three self-contained payloads (paths, not text), spawns the three lenses in one message, validates each digest with digests.py validate panelist <lens> --require-tools, re-spawns on exit 1 or exit 3, presents three labelled sections faithful to the digests with no synthesis.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "low",
    "format_precision": "medium",
    "context_volume": "medium",
    "exploration_breadth": "low",
    "blast_radius": "low",
    "downstream_verification": "mechanical (digests.py validate panelist <lens> --require-tools)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": 3,
    "recommended_model_step": "standard",
    "recommended_effort": "low",
    "rationale": "Dispatch, validation and labelled transcription with a fully mechanical check and a free fix round; D-010 removed the error-prone hand-retyping. The session's effort is one setting per run, so this step never sets it.",
    "confidence": "high",
    "evidence": [
      "skills/spec-discover/contracts/run.md:73-81 — \"Every returned digest is validated against this grammar before Stage 5 reads a field from it … exit 0 valid, exit 1 with the problems, exit 3 when the reply's first line, its `tools:` report, lacks Read … Either burns no round, and no field of it is read.\"",
      "skills/spec-discover/SKILL.md:114-117 — \"Present the three angles distinctly labeled — `### The Visionary`, `### The Cynic`, `### The Minimalist` — faithful to the digests, with at most a sentence of framing each. No synthesis yet.\"",
      "skills/spec-discover/decisions/010-payload-by-path.md:3-5 — \"The payload contract had the session retype one lens section and `protocol/panel-protocol.md` byte-verbatim into every spawn — unchecked hand-assembly, three times per run.\""
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "orchestrator",
    "lens_or_step": "stage 3 — trade-off matrix",
    "what_it_does": "Renders one markdown table (Angle / Pros / Cons / Implementation speed / Best when) over the three digests, honest pros for the Cynic, a coarse speed word plus one clause, no recommendation; presents and stops.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "medium",
    "format_precision": "medium",
    "context_volume": "medium",
    "exploration_breadth": "low",
    "blast_radius": "low",
    "downstream_verification": "human-gate (prose and eval only; no checker)",
    "self_correction_available": "none",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Cross-document synthesis of three digests with one real judgement (an honest pros column for the Cynic). The user reads the table and chooses; a smuggled recommendation is visible to them. No mechanical check, so effort medium rather than low.",
    "confidence": "medium-high",
    "evidence": [
      "skills/spec-discover/SKILL.md:129-133 — \"The table carries no recommendation — the Cynic's \"pros\" are honest (what treating it as the main lens gets you), and \"Best when\" states the situation, not a verdict. Present the table and stop; the next move is the user's.\"",
      "skills/spec-discover/observations/rule-ledger.md:16 — \"| The matrix carries no recommendation; the user picks | SKILL.md principle 4 | prose |\"",
      "skills/spec-discover/evals/results/2026-10-04-b2.md:11 — \"C1: pass — stage 3 renders exactly ONE markdown table, header exactly `| Angle | Pros | Cons | Implementation speed | Best when |`, three rows, no recommendation sentence in or around it\""
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "orchestrator",
    "lens_or_step": "stage 4 — socratic refinement (single questions, soft cap five)",
    "what_it_does": "Guides the user to select or blend with single questions, one per turn, each shaped by the previous answer; suggests answers; stops at five or when a direction emerges; summarizes the selection and rejections and asks for confirmation.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "high",
    "format_precision": "medium",
    "context_volume": "high",
    "exploration_breadth": "low",
    "blast_radius": "medium",
    "downstream_verification": "human-gate (confirm-stage)",
    "self_correction_available": "confirm-stage",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Open-ended facilitation: each question is chosen from the whole conversation and reshaped by the answer; the summary names a blend in the user's terms. Blast medium (the direction is chosen here) but every move is the user's answer and the step ends in confirmation, so a miss is not silent: standard, effort high.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-discover/SKILL.md:137-141 — \"Guide the user to select or blend the approaches with single questions, strictly one per turn, each shaped by the previous answer — sharpen scope, surface the blend, kill options.\"",
      "skills/spec-discover/SKILL.md:143-146 — \"Soft cap: five questions. After the fifth — or the moment a direction is clearly emerging — stop asking and summarize the selection or blend in two or three sentences, naming what was rejected and why, and ask for confirmation as the final question.\"",
      "skills/spec-discover/evals/results/2026-10-04-b2.md:14 — \"the direction (\"Minimalist cut, tempered by the Cynic\") appears only as the user's confirmed selection; no lens, the table, or the assistant ever names a winner\""
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "orchestrator",
    "lens_or_step": "stage 5 — handoff (author idea brief, collision ask, mechanical gate)",
    "what_it_does": "Writes brainstorms/<name>.md from the template in five sections; maps every Cynic points: line into the risk table with an early warning and a mitigation or acceptance; seeds kill criteria and the first-week check; resolves a name collision with one question (hard stop if unanswered); runs scripts/check.py to exit 0; names /spec-define <name>.",
    "current_model": "session model (no brief)",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "high",
    "exploration_breadth": "low",
    "blast_radius": "medium",
    "downstream_verification": "both (mechanical: scripts/check.py exit 0; human: judgment-only dealbreaker mapping, the user's rationale, observable kill evidence)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": 0,
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Cross-document synthesis under a parser-checked template: high reasoning, high precision. Blast medium: the brief seeds /spec-define as 'input, never a contract'. The mechanical gate covers every shape failure with fix-and-rerun and the overwrite is fenced by one question and a hard stop, so not frontier.",
    "confidence": "medium-high",
    "evidence": [
      "skills/spec-discover/SKILL.md:192-195 — \"The checker is mechanical: judge yourself the dealbreaker mapping (every Cynic `points:` line, or in `handoff` mode every risk raised in the discussion), whether the rationale is genuinely the user's, and whether the kill evidence is observable.\"",
      "skills/spec-discover/SKILL.md:247-249 — \"Panel digests live only in the conversation — they are not persisted.\"",
      "skills/spec-discover/gates/handoff.md:36-51 — \"the five template sections are present exactly once, in the pinned order, and non-empty … the risk table has at least one data row, and every row names an early warning and a mitigation or explicit acceptance … kill criteria are present.\"",
      "skills/spec-discover/gates/handoff.md:76-77 — \"A handed-off spec is pre-spec intent: `/spec-define` consumes it as input, never as a contract.\""
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "panelist",
    "lens_or_step": "visionary",
    "what_it_does": "Argues the generous reading at full conviction: the 10x consequence, the compounding leverage, the user who falls in love, the adjacency unlocked; returns angle/pitch/points(2-3)/watch as a strict digest.",
    "current_model": "inherit",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "low",
    "downstream_verification": "both (mechanical: digests.py schema, shape only; human: stage 2-3 presentation)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": 1,
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Open-ended creative synthesis with nothing in the payload or repo that supplies the answer; the weak-model failure is generic filler, which no checker detects. Precision is high but mechanically verified with a free re-spawn, so the step follows reasoning. Blast low: the user chooses.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-discover/protocol/lenses.md:21-26 — \"Find the 10x consequence: not \"the feature, but more of it\" — the qualitatively different place this reaches if the core bet lands.\"",
      "skills/spec-discover/protocol/panel-protocol.md:47-49 — \"If a point would survive being pasted under any idea whatsoever, it is filler — cut it.\"",
      "skills/spec-discover/agents/panelist.md:39-42 — \"Do not read the repo unless the payload names an area.\"",
      "skills/spec-discover/scripts/digests.py:146-151 — \"def _panel(lens: str, tail: Field | None = None) -> tuple[Field, ...]: return (Field(\"angle\", (\"line\", _enum(ANGLES[lens]))), Field(\"pitch\", (\"line\", TEXT)), Field(\"points\", (\"lines\", 2, 3, False, TEXT)), Field(\"watch\", (\"line\", TEXT)),\""
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "panelist",
    "lens_or_step": "cynic",
    "what_it_does": "Runs the pre-mortem: lists and ranks the load-bearing assumptions, attacks the weakest, finds who rejects the idea, totals the hidden costs, steelmans not building it; returns angle/pitch/points(2-3: the dealbreakers)/watch/kill.",
    "current_model": "inherit",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "medium",
    "downstream_verification": "both (mechanical: digests.py schema; human: presentation plus the judgment-only stage-5 dealbreaker mapping)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": 1,
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Adversarial judgement, and the one lens whose fields have mandatory downstream consumers (every points: line must reach the risk table; kill: seeds the kill criteria) and a held-out eval (B5). Still a digest the human reads before any brief exists, so standard by heuristic 1; the only lens worth a quality-first step to frontier.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-discover/protocol/lenses.md:58-61 — \"Read the restated idea and list its load-bearing assumptions — the beliefs that must hold for the idea to work at all. … Rank them; attack the weakest.\"",
      "skills/spec-discover/protocol/lenses.md:87-91 — \"`points:` (2–3 lines, each assumption/blocker/cost-grounded — these are the dealbreakers the handoff must map) … `kill:` (the observable evidence that should stop the project).\"",
      "skills/spec-discover/protocol/panel-protocol.md:10-14 — \"A lens that hedges toward the middle — \"on the other hand\" both-sidesing — is a wasted seat\"",
      "skills/spec-discover/contracts/run.md:83-85 — \"a **dealbreaker** is a line of the Cynic's `points:`; its `watch:` supplies a risk's early warning where one fits; its `kill:` seeds the kill criteria\"",
      "skills/spec-discover/evals/cases.md:72-81 — \"B5 — The weak idea is told it's weak … **Held-out**: yes\""
    ]
  },
  {
    "skill": "spec-discover",
    "unit": "panelist",
    "lens_or_step": "minimalist",
    "what_it_does": "Reduces the idea to one core value, finds the thinnest delivery, writes the day-one cut list, names the fastest proof; returns angle/pitch/points(2-3)/watch(the creep signal)/proof.",
    "current_model": "inherit",
    "current_effort": "none (no line; harness default)",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "low",
    "downstream_verification": "both (mechanical: digests.py schema, shape only; human: stage 2-3 presentation)",
    "self_correction_available": "fix-rounds",
    "spawns_per_run": 1,
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Abstraction and design judgement (the single core value; the cheapest falsifying experiment): the same reasoning class, spine, protocol, grammar and payload size as the other seats. Its outputs are consumed conditionally, so blast low. Nothing distinguishes it on the rubric from the visionary.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-discover/protocol/lenses.md:101-104 — \"reduce it to its ONE core value — the single relief it provides that no simpler thing provides. If you cannot name it in a sentence, that unnamedness is your first point.\"",
      "skills/spec-discover/protocol/lenses.md:110-112 — \"Find the fastest proof: the cheapest experiment that tests whether the core value is real — measured in hours, not sprints — and what it would observe.\"",
      "skills/spec-discover/contracts/run.md:86-87 — \"the Minimalist's `proof:` is the first-week check when its cut is chosen.\""
    ]
  }
]
```

## 5. Pinning surface for this skill

**Source of truth**
- `S/agents/panelist.md:10` — `model: inherit` (the only model line in the skill); `:11` — `tools: Read, Grep, Glob`. No `effort:` line exists.

**Tests that fail if the panelist's model or effort line changes**
- `S/tests/test_flow_contracts.py:92` — `PanelContractTests::test_panelist_brief_is_def_generator_compatible` asserts `"model: inherit"` is in the frontmatter (and `:93` pins `tools: Read, Grep, Glob`). Any change to the model value fails it.
- `tools/tests/test_omp_defs.py:98-102` — `ModelTierTests::test_tiered_set_matches_decisions_012_and_016` pins the non-`inherit` set to exactly `{"spec-analyst", "spec-developer"}`: setting the panelist to `sonnet` fails it.
- `tools/tests/test_omp_defs.py:117-125` — `test_thinking_level_unaffected_by_model_tier` asserts no `thinking-level` line for `(analyst, developer, architect, tester, auditor)` only: the panelist is **not** covered, so an `effort: low` on the panelist would pass this suite (a gap in the pin, not a licence).
- `S/tests/test_digests.py` — pins the digest grammar and the `--require-tools` exit 3 (`PanelDigestTests`); unaffected by a model change, but it is the mechanical backstop the recommendation leans on.

**Generators and generated surfaces**
- `tools/omp-defs.py:129-130` — `if model and model != "inherit": fm.append('model: "@smol"')`: **any** non-`inherit` value becomes omp's cheap alias. There is no frontier token; a `sonnet+1`-style value would be ported to the *cheapest* tier. `:136-137` — only `effort: low` is acted on (`thinking-level: low`); `medium` and `high` are parsed and dropped, so "effort: high" is a no-op on omp.
- `tools/agent-defs.py:26-29` — Droid defs force `model: inherit ALWAYS`; "model steps belong on the Task call (complexity), not the def". Neither `S/SKILL.md` nor the brief names a complexity for the panelist spawn (`HARNESS-FACTS.md:36`).
- `tools/agent-defs.py:17-19, 44-46` — opencode and Kilo omit `model`: the panelist runs at the session default there regardless of the brief.
- Root `agents/panelist.md` — the agy persona, a byte-verbatim **committed** copy regenerated by `tools/agent-defs.py` (`:50-55`); `python3 tools/drift-check.py`'s personas probe fails on a stale copy (`tools/drift-check.py:262-290`). Regenerate after any brief edit; never hand-edit.
- `plugin.json` / `marketplace.json` — not affected: "SKILL.md carries no tools/model/effort fields" (`tools/plugin-manifest.py:49`).

**Rubric and kit rules**
- `rubrics/skills-and-agents-review-rubric.md:134-137` (G6) and `tools/grade.py:70-77` — provider-specific names are defects; `sonnet` is the one exempt alias.
- `GLOSSARY.md:46` — a model step is "a step relative to the brief's own model, never a model id" (spec-build D-052).

**ADRs that bound the decision (append-only — a change is a new D-014)**
- None in `S/decisions/` decides the panelist's model step today (a grep of the directory for `model|effort|sonnet|smol` hits only D-002's prose "inherits the visionary framing"). The ADRs that constrain it: D-002 (independence; "If lens digests start sounding interchangeable, fix the payload, don't merge the spawns"), D-007 (one archetype, lens payloads), D-011 / D-012 / D-013 (digest validation, the tools report, failed-spawn-vs-fix-round — the mechanical self-correction that justifies no step-up), D-006 / D-010 (one wave, payload by path — the small context). Kit-level: spec-design D-012:38-40 ("those two should not run cheaper without the same kind of explicit, reviewed decision"), spec-design D-016:15-17 (a reviewer stays at the full model because adversarial judgement has no mechanical backstop — the closest analogue for the Cynic).

**Evidence base (what any decision can rest on)**
- None per spawn: spec-discover keeps no run ledger and records only the `handoff_check` event (`S/scripts/check.py:259`); "Panel digests live only in the conversation — they are not persisted" (`S/SKILL.md:248-249`). A scorecard built on `runs/ledger.jsonl` cannot see the panelist at all.
- Evals B1–B5 record pass/fail only; no result names the model that answered (`HARNESS-FACTS.md:85` — no harness surface reports the resolved model back to the kit). The one recorded field failure of the panel (0.3.0: insular reasoning from stale snapshots, `S/CHANGELOG.md:146-150`) was fixed in 0.4.0 by protocol rules — "Deep thinking is pinned, not hoped for" (`S/CHANGELOG.md:160-166`) — not by a model change.

**Harness notes**
- omp: `inherit` → no model line (session model), `tools:` lowercased (`tools/omp-defs.py:21-29`); under omp "a spawned subagent's reachable surface is narrower than its frontmatter" (`HARNESS-FACTS.md:35`), which is why the `tools:` report and exit 3 exist.
- zcode: "zcode takes no agents install step at all" (`HARNESS-FACTS.md:30`) — the generic spawn carries the brief body in the payload and the brief's `model:` line has no effect.
- Droid: Spec Mode clamps spawned subagents read-only (`HARNESS-FACTS.md:36`) — harmless here, the panelist is read-only by design.
- No HARNESS-FACTS row mentions `effort` or `thinking` (grep: no matches), so whether any harness acts on `effort: medium|high` in a brief is unrecorded.
