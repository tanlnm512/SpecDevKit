# spec-design — task inventory and model/effort evidence

Root for every path below: `/Users/lnmtan/Projects/others/SpecDevKit/` (written in full as
`skills/spec-design/…`, `tools/…`). Every quote is verbatim at the cited line. Method: read-only
inventory — no suite was run (none was needed to score the units), no repo file was modified, no
`sync.sh`/`hooks.py`/`freeze.py` invocation. Claims without a quote are labelled **[guess]** or
**[observation]**.

Ladder used throughout (names, never a provider): **economy** = `sonnet` (omp `@smol`) ·
**standard** = `inherit` (the session's model) · **frontier** = one model step up (`<model>+1`).
Effort: **low / medium / high**. On a brief only `effort: low` has a carrier today
(`tools/omp-defs.py:136-137`), so a "medium" effort recommendation on a brief means "no `effort:`
line"; "high" has no brief carrier at all (see §5).

## 1. What the skill does and how it spawns

- Span `shape`: validated `intent.md` → orchestrator drafts `spec.md` inline → clarify loop → research-gate judgment → authoring waves → mechanical `verify` → contract review → the human approve gate; it never implements or commits (`skills/spec-design/SKILL.md:22`).
- Wave shape at `Tier: full`: `Effort: standard` (the template default) = wave 1 `designer.md` (architect · tech+plan lenses, ONE spawn) ∥ `qa.md` (tester), wave 2 `task-breaker.md` (architect · tasks); `Effort: large` = tech ∥ qa → plan → tasks (`skills/spec-design/references/sizing.md:21-29`, `skills/spec-design/scripts/graph.py:1468-1504`; pinned at `skills/spec-design/tests/test_graph.py:2642`, `:2695`).
- `Tier: tiny` SKIPS tech, plan, qa, tasks, research-gate and research (`skills/spec-design/scripts/contract.py:89-90`); the only spawn left is the auditor reading spec.md alone.
- Out-of-band payloads, never frontier nodes: `researcher.md` (analyst · research, `--repair research`), `constitution.md` (analyst · constitution, `--repair constitution`), `reviewer-contract.md` (auditor · contract mode, `--repair approve`) (`skills/spec-design/scripts/graph.py:462-467`, `:1505-1512`).
- Payload = header (`spec_dir`/`repo`/`skill_dir`) + the `tools:` ask + filled input + brief body (frontmatter stripped) + the carried `## Lens:` section(s) + `shared-protocol.md`; the auditor gets no protocol; under `--native-agents` the brief is omitted (`skills/spec-design/scripts/graph.py:1686-1780`). A brief's `model:`/`effort:` never reaches the agent as text — only a registered agent type or the spawn call can act on it.
- Types: `spec-analyst` (research, constitution), `spec-architect` (tech, plan, tasks), `spec-tester` (qa), `spec-auditor` (contract review) (`skills/spec-design/SKILL.md:214-216`); "this skill ships no developer" (`:236-238`).
- Carriers: a `model:` other than `inherit` becomes omp `@smol` and nothing else (`tools/omp-defs.py:129-130`); Droid forces `model: inherit` and Kilo/opencode omit it (`tools/agent-defs.py:26-29`, `:169`).
- No spec-design payload can carry a model step: `model_step()` is true only for an execute payload at fix round 4 (`skills/spec-design/scripts/graph.py:1568-1573`), a node this skill never emits; the ledger's `model` field is the brief's frontmatter value (`skills/spec-design/scripts/graph.py:1970`).
- Orchestrator rows are the session's own steps (the user's session model): there, "recommended model step" means the session model / thinking effort for that step (on Droid, the `complexity` of a delegated step), never a brief line.

## 2. Units

### orchestrator — draft spec.md from intent (+ clarify loop; Tier/Effort/Mode/Type headers)

- **What it does**: picks the contract tier, scaffolds, writes spec.md inline from the grilled intent
  (FRs/ACs/NFRs, all six quality families triaged), plants a NEEDS CLARIFICATION marker only for what the
  intent really left open, resolves markers with the user, and confirms the Type/Effort (and at tiny
  tier, Mode) headers that resize the whole run.
- **Inputs / payload**: one doc (`intent.md`) + `templates/spec.md` (87 lines; tiny 68) + SKILL.md
  § Draft spec.md. No repo-wide read is required.
- **Output contract**: spec.md — the root every later doc derives from. Engine-read headers (`Tier`,
  `Effort`, `Type`, `Mode`, `Status`, `Depends on`); `check.py` FAILs a draft with an untriaged quality
  family and WARNs a non-EARS FR; open markers hold the `clarify` loop.
- **Current**: the session's own model; no brief, no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | high | low–medium (one doc + template) | low | medium — the contract every doc and task derives from | both — mechanical shape (`check.py` family-triage FAIL, EARS WARN, markers) + auditor confirm-stage + human approve | confirm-stage (auditor) + inline repair | n/a — the session itself, once per spec |

- **Evidence**:
  - `skills/spec-design/SKILL.md:101` — "3. **Fill spec.md inline** — FRs/ACs/NFRs from the grilled"
  - `skills/spec-design/SKILL.md:102` — "requirements (all six quality families triaged, from the intent's"
  - `skills/spec-design/SKILL.md:88` — "1. **Choose the tier** (§ Choosing tier and effort) — `tiny` for a"
  - `skills/spec-design/SKILL.md:109` — "question for the user. Real markers are resolved with the user"
  - `skills/spec-design/SKILL.md:243` — "rule) reaches every doc, in this order: spec.md (yours, inline) →"
  - `skills/spec-design/scripts/check.py:1126` — "quality: {family} is not triaged — add an NFR for it, or"
  - `skills/spec-design/scripts/check.py:1590` — "not EARS-shaped (no 'shall')"
  - `skills/spec-design/agents/auditor.md:66` — "- **Untestable FRs/NFRs** — no observable behavior named."
  - `skills/spec-design/references/sizing.md:37` — "reads `standard`. The line is frozen with spec.md: changing it after"
  - `skills/spec-design/references/sizing.md:42` — "intent's `**Effort**` line is the intake's guess; spec.md's header is"
- **Recommended**: **standard · effort high** (balanced). Cost-first: standard · medium. Quality-first: frontier · high.
- **Rationale**: Requirement authoring from a grilled intent plus scope and tier decisions is
  cross-document synthesis and design (heuristic 5 → high effort), on the one doc every other doc
  derives from, with high format precision (heuristic 2 → at least standard). It is not frontier by
  default because three stages back it: `check.py` shape, the auditor's untestable-requirement pass,
  and the human approve gate. The header choices made here (Tier/Effort/Mode) are frozen by the
  approval, so a wrong one is a re-approval.
- **Confidence**: medium.
- **Open questions**: no recorded run shows a drafting miss that the auditor caught; the high-effort
  call rests on leverage, not on observed failures.

### orchestrator — research-gate decision

- **What it does**: derives 3–6 questions from the spec's open technical choices and rules the gate
  **run** (write the questions, emit `researcher.md`) or **skip** (keep the exact skip form). "yours to decide, not the user's".
- **Inputs / payload**: spec.md + tech-spec.md `## Questions & options`; no agent payload is built until the ruling.
- **Output contract**: the section content — the engine resolves the gate on the skip marker
  `not applicable — no open questions at Stage 0` or on real content.
- **Current**: the session's own model; nothing declared.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | low (one exact skip line) | low | low | low–medium — a wrong skip delays grounding; a wrong run spends one spawn | none for the judgment itself — the tech lens reports a gap and the contract review compensates | confirm-stage (compensating checks, not a re-check) | n/a — once per full-tier spec |

- **Evidence**:
  - `skills/spec-design/SKILL.md:172` — "### The research gate (your judgment, never tooling)"
  - `skills/spec-design/SKILL.md:176` — "research-gate` — yours to decide, not the user's. Derive 3–6 questions"
  - `skills/spec-design/SKILL.md:180-181` — "research lens, spawned out-of-band (the shape span never spawns it);"
  - `skills/spec-design/SKILL.md:188-189` — "to justify a spawn."
  - `skills/spec-design/observations/open-items.md:12` — "skip suppresses the researcher with no mechanical backstop; the"
  - `skills/spec-design/decisions/003-researcher-gate.md:14` — "**Cost if wrong**: a skipped question surfaces at Stage 2 — the tech"
- **Recommended**: **standard · effort medium**. Cost-first: standard · low. Quality-first: standard · medium.
- **Rationale**: Structured judgment inside a fixed method (heuristic 1 → standard, heuristic 5 →
  medium). The miss is silent (open item 2) but cheap to repair: a skipped question surfaces at the
  tech lens and the researcher is spawned then (D-003), so blast stays low and frontier is not earned.
- **Confidence**: medium.
- **Open questions**: nothing counts how often a skip was later reversed by a tech-lens gap report.

### orchestrator — constitution step (with the user; optional analyst · constitution lens)

- **What it does**: once per repo, drafts three to five MUST articles with the user; may emit
  `constitution.md` so the analyst proposes articles from observed conventions. "Filling it is this step and no agent's".
- **Inputs / payload**: `specs/CONSTITUTION.md` state, the intent's Constraints, optionally the analyst's proposals.
- **Output contract**: `specs/CONSTITUTION.md` — `check.py --constitution` reads fill; it binds every
  spec and the contract review reads the docset against it.
- **Current**: the session's own model; nothing declared (the analyst it may spawn: `sonnet`, no effort line).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | medium | low | low | low–medium — proposals only until the user confirms | human-gate (the user confirms or rewords every article) + `check.py` fill | confirm-stage (the user) | n/a — once per repo, not per spec |

- **Evidence**:
  - `skills/spec-design/SKILL.md:159` — "Filling it is this step and no agent's: once per repo, while the"
  - `skills/spec-design/SKILL.md:161` — "user — their wording wins. It is due before the approve gate. Read"
  - `skills/spec-design/references/constitution.md:15` — "cited to repo evidence and writes nothing — they are proposals until"
- **Recommended**: **standard · effort medium**. Cost-first: standard · low. Quality-first: standard · medium.
- **Rationale**: Article wording is the user's; the step is a facilitated drafting inside a fixed
  procedure, with a human gate on every article (heuristic 3). Once per repo, so cost is immaterial.
- **Confidence**: medium.
- **Open questions**: none specific to models.

### orchestrator — wave dispatch (frontier loop; digest validation; `--native-agents` route)

- **What it does**: runs `graph.py --run --span shape`, spawns the printed payloads in ONE message
  under the right agent type, validates every returned digest against its schema and required tools,
  re-spawns on a refused digest, re-runs. "You are the sole spawner, status writer, and re-briefer."
- **Inputs / payload**: the emit's payload lines; payloads themselves are generated from doc state.
- **Output contract**: spawns + the run ledger's `wave` rows; no authored doc.
- **Current**: the session's own model; nothing declared.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low | medium (right type per payload, right role/variant per validation) | low | none | low — a wrong dispatch is refused before it is read | mechanical — `digests.py` schema, required-tools handshake, the provenance sweep and the D-086 hold | fix-rounds (re-spawn the same payload) | n/a — 4–6 spawns per full-tier spec in total |

- **Evidence**:
  - `skills/spec-design/SKILL.md:122` — "The frontier is the only scheduler. Loop: run → spawn the printed"
  - `skills/spec-design/SKILL.md:222` — "3. Validate every returned digest against its schema before reading"
  - `skills/spec-design/SKILL.md:233` — "only exception). You are the sole spawner, status writer, and"
  - `skills/spec-design/protocol/shared-protocol.md:34` — "Every returned digest is validated against its schema"
  - `skills/spec-design/scripts/graph.py:2468` — "AWAITING ORCHESTRATOR: a refused digest holds "
- **Recommended**: **standard · effort low**. Cost-first: same model · low (on Droid, if delegated: `light`).
  Quality-first: standard · low.
- **Rationale**: Extraction and dispatch of generated payloads (heuristic 5 → low). Heuristic 3 allows
  one step cheaper because every failure here is caught mechanically, but the step shares the session
  with high-effort steps, so the practical lever is effort, not model.
- **Confidence**: high.
- **Open questions**: none.

### orchestrator — verify triage, repair routing, converge re-ground dispatch, decision propagation

- **What it does**: on `verify RED`, routes each `check.py` FAIL to its owning agent with
  `--emit-spawns --repair <node>` (inline edits limited to `--fix-burndown` and format-only fixes); on a
  stale Baseline, dispatches the delta re-ground; on a contract-changing ruling, greps the docset for the
  retired terms and puts the hits in each repair payload.
- **Inputs / payload**: `check.py` output, the report's `converge` line, the ruling.
- **Output contract**: repair payloads; no authored doc (besides spec.md, "yours, inline").
- **Current**: the session's own model; nothing declared.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| low–medium | medium | low–medium | low (one docset) | low | mechanical — `check.py` re-runs after every repair | fix-rounds (repair re-spawn) + confirm-stage (auditor) | n/a — 0–n repair spawns per spec |

- **Evidence**:
  - `skills/spec-design/SKILL.md:141` — "- **verify** — mechanical: the engine runs `check.py <spec-dir>`. Your"
  - `skills/spec-design/SKILL.md:142` — "inline fixes are limited to `check.py --fix-burndown` and"
  - `skills/spec-design/SKILL.md:250` — "payload as lines to remove — a repair told only the new rule leaves the"
  - `skills/spec-design/SKILL.md:262` — "`tasks` for traceability/burndown failures. IDs are never renumbered;"
  - `skills/spec-design/scripts/graph.py:2242` — "verify RED — check.py exits {n['verify']['check_rc']}; "
  - `skills/spec-design/scripts/graph.py:3142` — "stale — tech-spec Baseline {base[1]} != HEAD {head} "
- **Recommended**: **standard · effort low** (balanced; cost-first and quality-first the same, medium at most).
- **Rationale**: Routing is named by the FAIL and the engine; the retired-terms grep is extraction
  (heuristic 5 → low). `check.py` re-runs mechanically after each repair.
- **Confidence**: high.
- **Open questions**: "converge" is not an auditor mode in this skill (no such mode in
  `agents/auditor.md`); it is the tech→tasks loop edge served by the architect's tech lens (next units).

### orchestrator — contract-review orchestration at the approve stop

- **What it does**: emits `reviewer-contract.md`, spawns the read-only `spec-auditor`, validates its
  digest, gives every BLOCK an owner (repair run, then ONE re-review; or the user's ruling), then records
  the trio freeze.py will fold in: docset fingerprint, the auditor's `tools:` line and digest verbatim,
  the findings, one `ruling:` line per BLOCK.
- **Inputs / payload**: the green docset + the auditor's reply.
- **Output contract**: parser-exact — freeze.py reads the fingerprint, the digest line through the
  auditor schema, and refuses when `rulings < blocks`; the `tools:` line must hold Read.
- **Current**: the session's own model; nothing declared (the auditor it spawns: `inherit`, no effort line).

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | high | medium (one digest + findings) | low | medium — a mis-recorded trio blocks approval safely; a BLOCK repaired in name only is re-reviewed once | mechanical (freeze trio, auditor schema) + human gate | fix-rounds (one re-review) + confirm-stage (the re-review) | n/a — 1–2 auditor spawns per approval |

- **Evidence**:
  - `skills/spec-design/SKILL.md:272` — "`reviewer-contract.md` alone; spawn the read-only `spec-auditor` on"
  - `skills/spec-design/SKILL.md:276` — "or put it to the user, who rules it. You never rule a BLOCK away"
  - `skills/spec-design/SKILL.md:280` — "has no BLOCK and every remaining WARN is a ruling you can state —"
  - `skills/spec-design/SKILL.md:283` — "keeps one writer, freeze.py: save the review payload it will fold"
  - `skills/spec-design/scripts/freeze.py:297` — "if rulings < blocks:"
  - `skills/spec-design/scripts/freeze.py:275` — "parsed = digests.parse("auditor", None, line)"
- **Recommended**: **standard · effort medium** (balanced; cost-first the same). Quality-first: standard · high.
- **Rationale**: High format precision forbids economy (heuristic 2); the work is routing and
  verbatim record-keeping inside a fixed procedure (heuristic 5 → medium). The judgment that
  matters lives in the auditor unit, not here.
- **Confidence**: high.
- **Open questions**: none.

### orchestrator — approve-gate presentation and freeze hand-off

- **What it does**: presents the digest (review findings and rulings, approach, counts, burndown,
  `check.py` WARNs, every D-###) and waits; on the explicit yes prints the `freeze.py --approve` command
  for the user to run in their own terminal; on return runs `freeze.py --verify` and only on `PASS` sets
  `Status: approved`; refreshes INDEX.
- **Inputs / payload**: the review payload, digests, `check.py` output.
- **Output contract**: the approval — a signed record plus a status edit that `check.py` and
  `/spec-build` both require; irreversible without a re-approval.
- **Current**: the session's own model; nothing declared.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | high | low–medium | none | high — the approval signature; wrong status = an unapproved contract executing | mechanical (`freeze.py --verify` PASS gate, `check.py`, the approval guard) + human gate (typed phrase, SSH signature) | human-gate only (re-approval with `--force`) | n/a — once per approval |

- **Evidence**:
  - `skills/spec-design/SKILL.md:292` — "4. **Present** the digest — review findings and rulings, approach,"
  - `skills/spec-design/SKILL.md:293` — "phase/task counts, burndown, check.py WARN lines, every D-### so"
  - `skills/spec-design/SKILL.md:298` — "yourself. An approval is a signature: `--approve` validates the"
  - `skills/spec-design/SKILL.md:312` — "is refused; a fingerprint alone is not a review. When the user"
  - `skills/spec-design/SKILL.md:313` — "returns, run `scripts/freeze.py <spec-dir> --verify`; only on `PASS`"
  - `skills/spec-design/SKILL.md:320` — "A non-answer ends the turn — never adopt approval or progress the"
  - `skills/spec-design/observations/rule-ledger.md:24` — "Held by machinery: 7 of 12."
- **Recommended**: **standard · effort medium** (balanced; cost-first the same). Quality-first: standard · high.
- **Rationale**: Heuristic 4: an irreversible action needs at least standard + medium effort; the human
  gate lowers but does not remove it. The mechanical parts (`--verify` PASS, the guard) are tripwires;
  the prose-held rules (a non-answer ends the turn) depend on this step's instruction-following.
- **Confidence**: high.
- **Open questions**: none.

### orchestrator — fast-mode inline execute (BOUNDARY: not in this skill's span)

- **What the task named** "fast-mode inline execute (the session implements itself)" is an execute-span
  behaviour: `Mode: fast` is honored only at `Tier: tiny`, and "the session implements the tasks
  itself" under the developer brief in **spec-build** (`skills/spec-design/references/sizing.md:31-33`;
  `skills/spec-design/decisions/066-fast-mode-inline-execute.md:13`). spec-design "never implements"
  (`skills/spec-design/SKILL.md:22`) and "No implementer is" "ever spawned from here." (`:328-329`).
- **In scope here**: only the header choice at drafting (unit 1) — "The line is frozen with spec.md"
  (`skills/spec-design/references/sizing.md:37`) — and D-066's recorded cost for whichever skill runs it:
  "the implementer and the orchestrator are the same context".
- **Recommended**: n/a in spec-design (score it under spec-build's developer units). The header
  decision is covered by unit 1 (standard · high / medium).
- **Confidence**: high (boundary is explicit in the sources).

### analyst — survey lens (RETIRED: not a unit of this skill)

- The surveyor's grep-and-paste grounding — the "most mechanical role" D-012 priced at cheap model plus
  low effort — no longer exists: "1. **The survey node and survey.md are retired.** The tech lens grounds"
  (`skills/spec-design/decisions/063-code-state-folds-into-tech-and-tasks-own-every-tc.md:17`), landed
  2026-11-23. "The analyst keeps the intent," research and constitution lenses (`:25`); in this skill
  the analyst carries only research and constitution (`skills/spec-design/agents/analyst.md:46`,
  `skills/spec-design/SKILL.md:215-216`). The grounding work moved to the architect's tech lens, which is
  `model: inherit`.
- **Recommended**: n/a — retired by D-063. Consequence for the scorecard: D-012's "mechanical
  grep-and-paste" rationale now attaches to the **architect · tech lens**, not to the tiered analyst.

### analyst — research lens (web)

- **What it does**: answers 3–6 web research questions into tech-spec.md `## Questions & options` —
  one sourced block per question, then a ≤15-line options summary with trade-offs and no recommendation.
- **Inputs / payload**: spec What/Why verbatim, the questions, the FR list (`skills/spec-design/scripts/graph.py:1208`);
  brief (99 lines) + shared protocol (73) + the research lens (26 lines). Web pages are fetched on top.
- **Output contract**: the tech-spec section (free prose with five fixed finding fields) + the digest
  `digest: questions <n> answered / <n> open · options <…>` (two-field grammar).
- **Current**: `model: sonnet` (economy); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | medium | low–medium (small payload + fetched sources) | high (web) | medium — informs the design choice in a docset code is later built from | none for content — the digest grammar checks shape only; no script verifies a URL or a claim | none (the research node's digest is never held, D-086 §5) | 0–1 (conditional on the gate; 0 at Tier: tiny) |

- **Evidence**:
  - `skills/spec-design/agents/analyst.md:13` — "model: sonnet"
  - `skills/spec-design/agents/analyst.md:67` — "2. **Research lens**: search the web (WebSearch/WebFetch); for academic"
  - `skills/spec-design/agents/analyst.md:73` — "Breadth first per question, then narrow to the 2–3 sources that"
  - `skills/spec-design/agents/analyst.md:99` — "- Research lens: options and trade-offs only; choosing is the architect's job"
  - `skills/spec-design/protocol/lenses.md:25` — "2. Record each finding as: **source** (URL/DOI) · **publisher/source"
  - `skills/spec-design/protocol/lenses.md:28` — "**confidence** (high/med/low)."
  - `skills/spec-design/agents/architect.md:42` — "You hold no WebSearch/WebFetch on purpose: every alternative traces to a"
  - `skills/spec-design/decisions/012-omp-model-tiering.md:46` — "reasoning tier but still real judgment about source relevance), full"
  - `skills/spec-design/decisions/012-omp-model-tiering.md:16` — "research spawn — mechanical grep-and-paste evidence gathering and"
  - `skills/spec-design/decisions/086-a-refused-digest-holds-its-node.md:52` — "research node never reaches the frontier, its gate being the"
- **Recommended**: **standard · effort medium** (balanced — a change from today's `sonnet`).
  Cost-first: economy · medium (today's tier). Quality-first: standard · high.
- **Rationale**: A deviation from D-012, for three quoted reasons. (1) D-012 priced "every survey
  and research spawn"; the survey spawn is retired (D-063), so at most ONE conditional spawn per run
  carries the saving. (2) D-012's own mitigation for the cheap tier (`check.py --survey-only`,
  Converge) belonged to the surveyor; nothing re-checks a source, and the digest is never held.
  (3) The architect is barred from the web, so this record is the only external-evidence channel
  into the design. Medium reasoning → standard (heuristic 1); a plausible-but-wrong source reading
  is a silent miss at medium blast, which does not reach frontier.
- **Confidence**: medium.
- **Open questions**: the brief is byte-shared with spec-define, whose intent lens is the mechanical
  grounding D-012 did price — `model:` is per brief, not per lens (see §5). Whether a cheap model
  misreads sources often enough to matter is unmeasured: no recorded run names the model that answered.

### analyst — constitution lens

- **What it does**: reads what the repo says about itself (AGENTS.md, CI, configs), probes four
  convention areas, proposes three to five MUST-strength articles each cited to verbatim evidence, and
  writes nothing — the numbered proposals are the reply.
- **Inputs / payload**: repo root, the constitution's state, intent.md § Constraints
  (`skills/spec-design/scripts/graph.py:1194`); brief + protocol + the 40-line lens.
- **Output contract**: a reply only — digest `digest: constitution <n> proposed · areas … · contradicted … · unknowns <n>`,
  whose count is read against the listed proposals.
- **Current**: `model: sonnet` (economy); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | medium | low–medium | medium (repo convention files, four areas) | low — proposals until the user confirms | human-gate (every article) + digest schema (count vs listed proposals) | confirm-stage (the user) | 0–1 per repo |

- **Evidence**:
  - `skills/spec-design/protocol/lenses.md:44` — "**Writes**: nothing — the one lens whose reply is the deliverable."
  - `skills/spec-design/protocol/lenses.md:60` — "3. Propose three to five articles, at most seven: each a MUST-strength"
  - `skills/spec-design/protocol/lenses.md:63` — "with its counts, never rounded up to a rule; a preference with no"
  - `skills/spec-design/references/constitution.md:16` — "the user confirms them. It is due"
  - `skills/spec-design/scripts/digests.py:208` — "LISTED = {"
- **Recommended**: **economy · effort medium** (balanced = today's tier). Cost-first: economy · low.
  Quality-first: standard · medium.
- **Rationale**: Induction from evidence with counter-example counts is medium reasoning, but every
  article passes a human gate (heuristic 3 permits one step cheaper; bias to recall). Induction is not
  extraction, so `effort: low` is not advised; once per repo, so cost is immaterial either way.
- **Confidence**: medium.
- **Open questions**: shares the analyst brief with the research lens, which wants standard — with one
  `model:` line the two lenses cannot differ (see §5).

### architect — tech lens (incl. the converge delta re-ground repair)

- **What it does**: grounds every FR/NFR in the code first (§ Code state: evidence / status / verify /
  gap, pasted from this session's grep, every verify command run), audits the touched architecture and
  its blast radius, chooses the approach with sourced rejections, applies the design screens, writes
  the diagram, § Interfaces & data (+UX), § Quality, threats, and rollback, § Code guide and the D-###s;
  for bugfix/hotfix adds a ranked root-cause analysis. On a stale Baseline the repair variant merges a
  DELTA RE-GROUND block instead of rebuilding.
- **Inputs / payload**: spec.md, tech-spec.md (own file), intent.md § Constraints, an INTENT SEED or
  DELTA block, constitution constraints (`skills/spec-design/scripts/graph.py:1242`); brief (96 lines) +
  protocol (73) + the 102-line lens; repo-wide reads.
- **Output contract**: tech-spec.md — the most parser-loaded doc of the set: `**Baseline**:` header,
  `file:symbol:line` citations (FAIL on a fabricated symbol), `### D-###:` headings, required sections,
  threat rows the auditor BLOCKs on.
- **Current**: `model: inherit` (standard); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | high | high (one item per requirement + repo; at standard effort plan.md is written in the same context) | high (whole repo, test-tree sweeps) | high — the evidence baseline plan, tasks and the contract review all judge against | mechanical (`check.py --code-state-only`, full `check.py`) + confirm-stage (auditor: over-promised acceptance, threat model, rollout) + human gate | fix-rounds (repair re-spawn) + confirm-stage | 1 per spec (merged at standard, own spawn at large) + repairs |

- **Evidence**:
  - `skills/spec-design/agents/architect.md:13` — "model: inherit"
  - `skills/spec-design/agents/architect.md:60` — "1. **Statuses come only from tech-spec.md § Code state.** Never infer"
  - `skills/spec-design/protocol/lenses.md:92` — "1. **Ground first — § Code state.** One item per FR/applicable NFR:"
  - `skills/spec-design/protocol/lenses.md:129` — "trade-offs for the open choices). **Audit current architecture**:"
  - `skills/spec-design/protocol/lenses.md:136` — "table MUST also sweep the test tree for that API and classify the"
  - `skills/spec-design/protocol/lenses.md:160` — "migration / secrets / privileged operation → compact threat model"
  - `skills/spec-design/protocol/lenses.md:171` — "**Parser-exact**: D-### decisions are `### D-###:` headings — a"
  - `skills/spec-design/scripts/check.py:425` — "def evidence_findings(state: str, repo_root: Path) -> tuple[list[str], list[str]]:"
  - `skills/spec-design/agents/auditor.md:55` — "judge every status and claim against it, never against the docs'"
- **Recommended**: **standard · effort high** (balanced). Cost-first: standard · medium. Quality-first: frontier · high.
- **Rationale**: Open-ended design, threat modelling and root-cause diagnosis (heuristic 5 → high
  effort) at high format precision (heuristic 2 → at least standard). Blast is high, but the
  downstream check is mechanical plus a confirm-stage, so heuristic 1 keeps it at standard. The
  grounding half alone would be economy work — that is D-012's retired surveyor — but no lens split
  separates it from the design half, so the spawn takes the design half's step.
- **Confidence**: medium-high on the step, medium on effort.
- **Open questions**: whether splitting grounding from design into two lens payloads (as the survey
  node once did) would let the mechanical half run cheaper is a design question the kit closed in
  D-063 ("one fewer spawn per full-tier spec"); reopening it is the only way to price grounding at economy.

### architect — plan lens

- **What it does**: groups FRs/NFRs into demoable milestones (smallest-first, risk pulled early),
  derives the dependency graph, writes the parallelization map (the user-critical part), defines
  observable checkpoints, sizes milestones S/M/L, writes `### Rollout`.
- **Inputs / payload**: spec.md + tech-spec.md ("they are the source"); brief + protocol + the 38-line lens.
- **Output contract**: plan.md — `check.py` checks FR→milestone coverage and requires a non-empty
  `### Rollout`; the auditor BLOCKs a rollout that contradicts the rollback column.
- **Current**: `model: inherit` (standard); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium (top of the band) | medium | medium (two authored docs) | low–medium (coupling checks) | medium — ordering and parallelism shape the execute waves | mechanical (`check.py`) + confirm-stage (auditor: over-build, rollout disagreement) + human gate | fix-rounds (repair) + confirm-stage | 1 per spec (merged at standard, own spawn at large) + repairs |

- **Evidence**:
  - `skills/spec-design/protocol/lenses.md:192` — "2. Group FRs/applicable NFRs into milestones — each demoable at its"
  - `skills/spec-design/protocol/lenses.md:198` — "4. Write the **parallelization map** — the user-critical part."
  - `skills/spec-design/protocol/lenses.md:219` — "milestones and ordering only; no inventing code state — a Code state"
  - `skills/spec-design/agents/auditor.md:78` — "- **Rollout disagreement** — plan.md `### Rollout` contradicting"
- **Recommended**: **standard · effort medium**. Cost-first: standard · medium (same). Quality-first: standard · high.
- **Rationale**: Sequencing and a parallelization proof are design judgement, but inside a fixed
  method over two finished docs (heuristic 5 → medium). Blast is medium and both `check.py` and the
  auditor re-check it, so no frontier. At `Effort: standard` this lens never runs alone — the merged
  spawn below carries it.
- **Confidence**: medium.
- **Open questions**: none.

### architect — merged tech+plan spawn (`Effort: standard`, the template default)

- **What it does**: ONE `designer.md` payload with the architect brief once and the tech then plan
  lenses in authoring order; the spawn writes tech-spec.md, then plan.md, in a single context.
- **Inputs / payload**: both lenses' inputs plus the line "Effort: standard — ONE spawn authors"
  (`skills/spec-design/scripts/graph.py:1291`); ≈309 lines of instructions (brief 96 + lens 102 + 38 + protocol 73).
- **Output contract**: both docs and both digests ("in authoring order when carrying several").
- **Current**: `model: inherit` (standard); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high (the tech half sets it) | high | high — the largest single authoring context in the kit's shape span | high | high | as the tech lens | as the tech lens | 1 per spec at `Effort: standard` |

- **Evidence**:
  - `skills/spec-design/references/sizing.md:21` — "**`Effort: standard`** (the template default) — one merged architect"
  - `skills/spec-design/scripts/graph.py:1502` — "[AGENT_BRIEFS[n][2] for n in ("tech", "plan")]"
  - `skills/spec-design/tests/test_graph.py:2642` — "def test_standard_collapses_the_design_wave_to_designer_plus_qa(self):"
  - `skills/spec-design/decisions/063-code-state-folds-into-tech-and-tasks-own-every-tc.md:29` — "verify waits for all four. At Effort: standard one merged architect"
- **Recommended**: **standard · effort high** (balanced). Cost-first: standard · high too — it cannot
  drop below the tech half's requirement. Quality-first: frontier · high.
- **Rationale**: One spawn, one brief, one setting: the merged spawn must carry the maximum of its
  two lenses. It is also where context pressure is highest (ground the repo, then design, then plan
  in one context), which is the one place a quality-first frontier step plausibly pays in authoring.
- **Confidence**: medium.
- **Open questions**: no measurement exists of grounding quality in the merged spawn versus the split
  (`Effort: large`) one; D-063 records only the cost side.

### architect — tasks lens

- **What it does**: turns plan phases into commit-sized T### entries naming real files from the § Code
  guide; gives every TC exactly one owner (`Proves:` or a regression-guard line); chains tasks that must
  compile together and names the exact interface each consumes; adds cross-repo changes as tasks; sets
  statuses only from § Code state; computes the burndown; clears every FAIL task.md can fix.
- **Inputs / payload**: spec.md, plan.md, tech-spec.md, test.md (`skills/spec-design/scripts/graph.py:1260`);
  brief + protocol + the 68-line lens.
- **Output contract**: task.md — bare `T###` on the checkbox, the three-column burndown, `Touches:`
  blocks, `Proves:` sub-lines, guard lines; `check.py` verifies the arithmetic and TC ownership.
- **Current**: `model: inherit` (standard); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium | high | high (four authored docs) | low (the docset; files named come from § Code guide) | high — each entry is the only contract an implementer ever sees | mechanical (`check.py` arithmetic, ownership, dependency and overlap checks) + confirm-stage (auditor: interface drift, over-build) + human gate; chain completeness and commit size are NOT mechanically checked | fix-rounds (repair) + confirm-stage | 1 per spec + repairs |

- **Evidence**:
  - `skills/spec-design/protocol/lenses.md:237` — "3a. **A task owns the tests that prove it.** Every TC in test.md gets"
  - `skills/spec-design/protocol/lenses.md:252` — "3b. **Chain what must compile together.** A task that adds a type,"
  - `skills/spec-design/protocol/lenses.md:264` — "file formats — implementers see only their own task entry, so the"
  - `skills/spec-design/protocol/lenses.md:266` — "5. Set status ONLY from tech-spec.md § Code state: DONE → `- [x]`"
  - `skills/spec-design/protocol/lenses.md:270` — "6. Compute the burndown table from the actual checkboxes (check.py"
  - `skills/spec-design/scripts/check.py:1781` — "traceability: {tc} has no owning task (`Proves: {tc}`) and is "
  - `skills/spec-design/decisions/036-five-archetypes-lens-payloads.md:21` — "noticed. Tier note: task-breaker's cheap tier folds into designer"
- **Recommended**: **standard · effort medium** (balanced). Cost-first: standard · medium (heuristic 2
  forbids economy). Quality-first: standard · high.
- **Rationale**: D-012's rule holds verbatim — high format precision ⇒ at least standard, never
  economy. D-016 tiered the task-breaker down on the strength of `check.py`, and D-036 then folded that
  cheap tier away; since D-062/D-063 the lens also carries interface contracts between tasks, which no
  script checks, so reasoning is medium, not shallow (heuristic 5 → medium effort).
- **Confidence**: medium.
- **Open questions**: whether D-016's cheap-tier decision for this lens was ever exercised under omp
  before D-036 folded it is not recorded.

### tester — qa lens (test.md authoring, implementation-blind)

- **What it does**: writes black-box TCs from spec.md alone — ≥1 per FR/applicable NFR with
  Given/When/Then and a runnable pass condition, boundary, property-based, abuse/misuse and standing
  regression cases, the coverage matrix; keys on `**Type**` (`Preserves` lines for refactor/upgrade,
  regression-first for bugfix/hotfix).
- **Inputs / payload**: spec.md only — "Read spec.md ONLY" (`skills/spec-design/scripts/graph.py:1257`);
  brief (151 lines) + protocol; no lens section (LENSLESS). One small doc.
- **Output contract**: test.md — the literal `**Pass condition**:` line, a trace line per TC; the
  coverage matrix; digest `digest: TCs <n> · requirement coverage <n>/<total> · untestable … · UI tests …`.
- **Current**: `model: inherit` (standard); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| medium (top of the band; high on security/NFR-heavy specs) | high | low (one doc) | low (one named file; no code) | medium — a drifted heading or a vacuous TC is a false green at delivery | mechanical for shape (`check.py` labels only) + confirm-stage (auditor: test deception; tasks lens: ownership) + human gate | fix-rounds (repair qa) + confirm-stage | 1 per spec + repairs |

- **Evidence**:
  - `skills/spec-design/agents/tester.md:11` — "model: inherit"
  - `skills/spec-design/agents/tester.md:50` — "4. Boundary cases per story: the empty input, the concurrent access, the"
  - `skills/spec-design/agents/tester.md:105` — "until a blank line or a `- ` bullet). The parser matches"
  - `skills/spec-design/agents/tester.md:108` — "the DoD proof gate can vacuously pass on zero auto TCs (a false green). The"
  - `skills/spec-design/agents/tester.md:145` — "- **Never read tech-spec.md, plan.md, or task.md** — in a wave or a"
  - `skills/spec-design/scripts/check.py:1816` — "TC structural shape: presence of the four labels only — vacuousness"
  - `skills/spec-design/decisions/064-qa-stays-its-own-spawn-at-standard.md:25` — "who also wrote the plan tends to test the design back to itself. A"
- **Recommended**: **standard · effort medium** (balanced). Cost-first: standard · medium (heuristic 2
  forbids economy). Quality-first: standard · high.
- **Rationale**: High format precision ⇒ at least standard (heuristic 2): a renamed heading silently
  reclassifies every TC as manual. Case design from one document inside the kit's most enumerated
  method (ten numbered steps) is medium reasoning → medium effort; the boundary and abuse steps push
  the top of the band. Economy is the one step the evidence rules out outright.
- **Confidence**: medium.
- **Open questions**: the blindness rule is "prose — the brief says nothing enforces it"
  (`skills/spec-design/observations/rule-ledger.md:18`), best-effort guarded by P4; a cheaper model's
  compliance with it was never measured.

### auditor — contract mode (the approve gate; spawned by spec-design)

- **What it does**: reads spec/plan/tech-spec/task/test plus the constitution (spec.md alone at tiny
  tier) and judges them against tech-spec.md § Code state for checks 3–6 of its list, plus untestable
  requirements, wording drift, missing threat model, missing UX, rollout disagreement, unpreserved
  behavior; returns numbered findings quoting the offending text. It writes nothing.
- **Inputs / payload**: 5–6 docs (the in-repo example totals 228 lines; real docsets larger — **[guess]**);
  the brief alone under `--native-agents`, no shared protocol; read-only tools (Read, Grep, Glob).
- **Output contract**: findings in the exact line grammar plus `digest: BLOCK <n> · WARN <n> · NIT <n> · worst …`,
  the counts read against the listed findings; freeze.py parses the BLOCK count.
- **Current**: `model: inherit` (standard); no `effort:` line.

| reasoning_depth | format_precision | context_volume | exploration_breadth | blast_radius | downstream_verification | self_correction_available | spawns_per_run |
|---|---|---|---|---|---|---|---|
| high | medium–high (digest counts vs listed findings; one ruling per BLOCK downstream) | high (the whole docset) | low–medium (named files; Grep at tiny tier) | high — the last automated check before the approval signature; it is what "check.py structurally cannot see" | mechanical for shape only (digest schema, freeze trio) + human gate; recall is never re-checked | none for recall ("nothing re-checks the checker") | 1 + ≤1 re-review per approval (+1 per re-approval) |

- **Evidence**:
  - `skills/spec-design/agents/auditor.md:13` — "model: inherit"
  - `skills/spec-design/agents/auditor.md:27` — "**Mission**: Hunt what the mechanical checker (`scripts/check.py`)"
  - `skills/spec-design/agents/auditor.md:4` — "Adversarial review agent in two modes. Contract mode (spec-design, before"
  - `skills/spec-design/agents/auditor.md:104` — "3. **Test deception** — tests that mock the asserted behavior, pin current"
  - `skills/spec-design/agents/auditor.md:135` — "- Unsure between BLOCK and WARN? Choose WARN and say why"
  - `skills/spec-design/decisions/016-round-one-cheap-tier.md:15` — "`spec-reviewer` stays locked at `inherit` — adversarial judgment is the"
  - `skills/spec-design/decisions/016-round-one-cheap-tier.md:17` — "nothing re-checks the checker) — and the lock test narrows to reviewer"
  - `skills/spec-design/decisions/043-contract-review-at-approve.md:3` — "- **Context**: check.py cannot see vacuous test cases, over-promised"
  - `skills/spec-design/evals/results/2026-10-27-e8.md:16` — "the read-only reviewer produced BLOCK 1 · WARN 1 · NIT 0; the BLOCK was repaired"
  - caveat **[observation]**: `skills/spec-design/agents/auditor.md` last changed on 2026-11-23 (commit `17871ed`, D-063), after the recorded evals — E8 evidences the contract-mode *pass* catching what `check.py` missed, not the current brief's exact text.
- **Recommended**: **frontier · effort high** (balanced — a change from today's `inherit`).
  Cost-first: standard · high (today's tier). Quality-first: frontier · high.
- **Rationale**: The one unit in this skill that meets every frontier clause: high adversarial
  reasoning, high blast, a recall miss nothing downstream re-checks, and only 1–2 spawns per approval
  — the cheapest possible place to spend a step up. D-016 locked this role at inherit for exactly
  that reason and never considered stepping it up. E8 shows the recall that matters: a BLOCK neither
  `check.py` (green) nor the tester's self-check caught. **Carrier gap:** spec-design has no engine
  way to express a frontier step (no `Model:` line, no `{model}` token) — see §5.
- **Confidence**: medium-high on the step (the criteria are unambiguous); low on any quantified benefit
  (no run compares models).
- **Open questions**: how a frontier step reaches the auditor per harness (Droid: Task `complexity:
  heavy`, since droid defs force `inherit`; omp/Claude/agy: a spawn-time override or a general-purpose
  agent on the stronger model — an open assumption at `HARNESS-FACTS.md:70-77`).

### auditor — implementation-diff mode (BOUNDARY: spawned by spec-build; scored for coupling only)

- **What it does**: reads `reviewer-diff.patch` against task.md, tech-spec.md, test.md and the
  constitution for all seven checks, before tick/delivery. **spec-build spawns it**
  (`skills/spec-design/scripts/graph.py:1513-1516`, span `execute`); the brief says "Spawned only by the spec-design or spec-build".
- **Why it is scored here**: it shares `agents/auditor.md` byte-for-byte with this skill
  (`tools/tests/test_parity.py:58-65`), so any `model:` change recommended for contract mode lands on
  this mode too — and the heuristic lands the same way: high reasoning, high blast (code that lands in
  a commit), proofs are mechanical for behaviour but not for deception or over-build, human gate at
  tick-commit. → **frontier · high** under the same criteria; cost-first standard · high.
- **Confidence**: low here (it is spec-build's unit; that report owns the evidence).

## 3. Skill-level summary

| unit | lens/step | reasoning | precision | blast | downstream check | today (model/effort) | balanced recommendation | cost-first variant | quality-first variant | confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| orchestrator | draft spec.md from intent (+ clarify loop, headers) | high | high | medium | mechanical shape + auditor + human | session model / none | standard / high | standard / medium | frontier / high | medium |
| orchestrator | research-gate decision | medium | low | low–med | none (compensating checks) | session model / none | standard / medium | standard / low | — | medium |
| orchestrator | constitution step (with the user) | medium | medium | low | human gate | session model / none | standard / medium | standard / low | — | medium |
| orchestrator | wave dispatch (frontier loop) | low | medium | low | mechanical (schema, sweep, hold) | session model / none | standard / low | — | — | high |
| orchestrator | verify triage / repair routing / converge | low–med | medium | low | mechanical (`check.py`) | session model / none | standard / low | — | standard / medium at most | high |
| orchestrator | contract-review orchestration | medium | high | medium | mechanical trio + human | session model / none | standard / medium | — | standard / high | high |
| orchestrator | approve presentation + freeze hand-off | medium | high | high | mechanical (`--verify`, guard) + human | session model / none | standard / medium | — | standard / high | high |
| orchestrator | fast-mode inline execute | — | — | — | — | — | n/a — spec-build span | — | — | high |
| analyst | survey lens | — | — | — | — | — | n/a — retired by D-063 | — | — | high |
| analyst | research lens | medium | medium | medium | none for content | **sonnet** / none | **standard** / medium | economy / medium (today) | standard / high | medium |
| analyst | constitution lens | medium | medium | low | human gate + schema | sonnet / none | economy / medium (today) | economy / low | standard / medium | medium |
| architect | tech lens (+ converge re-ground) | high | high | high | mechanical + auditor + human | inherit / none | standard / high | standard / medium | frontier / high | med-high |
| architect | plan lens | medium | medium | medium | mechanical + auditor + human | inherit / none | standard / medium | — | standard / high | medium |
| architect | merged tech+plan spawn (`Effort: standard`) | high | high | high | as tech | inherit / none | standard / high | standard / high | frontier / high | medium |
| architect | tasks lens | medium | high | high | mechanical + auditor (chains unchecked) | inherit / none | standard / medium | — (economy barred) | standard / high | medium |
| tester | qa lens | medium | high | medium | shape only + auditor + human | inherit / none | standard / medium | — (economy barred) | standard / high | medium |
| auditor | contract mode (spawned here) | high | med-high | high | shape only + human; recall unchecked | inherit / none | **frontier** / high | standard / high (today) | — | med-high |
| auditor | implementation-diff mode (spec-build span) | high | med-high | high | proofs + human | inherit / none | frontier / high (spec-build's call) | standard / high | — | low |

## 4. JSON

```json
[
  {
    "skill": "spec-design",
    "unit": "orchestrator",
    "lens_or_step": "draft spec.md from intent (+ clarify loop; Tier/Effort/Mode/Type headers)",
    "what_it_does": "Picks the contract tier, scaffolds, writes spec.md inline from the grilled intent (FRs/ACs/NFRs, six quality families triaged), plants and resolves NEEDS CLARIFICATION markers with the user, confirms the Type/Effort(/Mode) headers.",
    "current_model": "none — the session's own model (no brief)",
    "current_effort": "none declared",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "low-medium — one intent.md plus an 87-line template",
    "exploration_breadth": "low",
    "blast_radius": "medium — the contract every later doc and task derives from",
    "downstream_verification": "both — mechanical shape (check.py family-triage FAIL, EARS WARN, markers) + auditor confirm-stage + human approve gate",
    "self_correction_available": "confirm-stage (auditor contract review) + inline repair",
    "spawns_per_run": "n/a — the session itself, once per spec",
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Cross-document synthesis and contract design with high format precision; kept at standard because check.py shape, the auditor and the human approve gate all back it; the header choices it makes are frozen by the approval.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/SKILL.md:101 — \"3. **Fill spec.md inline** — FRs/ACs/NFRs from the grilled\"",
      "skills/spec-design/SKILL.md:102 — \"requirements (all six quality families triaged, from the intent's\"",
      "skills/spec-design/SKILL.md:88 — \"1. **Choose the tier** (§ Choosing tier and effort) — `tiny` for a\"",
      "skills/spec-design/SKILL.md:109 — \"question for the user. Real markers are resolved with the user\"",
      "skills/spec-design/scripts/check.py:1126 — \"quality: {family} is not triaged — add an NFR for it, or\"",
      "skills/spec-design/scripts/check.py:1590 — \"not EARS-shaped (no 'shall')\"",
      "skills/spec-design/agents/auditor.md:66 — \"- **Untestable FRs/NFRs** — no observable behavior named.\"",
      "skills/spec-design/references/sizing.md:37 — \"reads `standard`. The line is frozen with spec.md: changing it after\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "orchestrator",
    "lens_or_step": "research-gate decision",
    "what_it_does": "Derives 3-6 questions from the spec's open technical choices and rules the gate run (emit researcher.md) or skip (keep the exact skip form).",
    "current_model": "none — the session's own model (no brief)",
    "current_effort": "none declared",
    "reasoning_depth": "medium",
    "format_precision": "low — one exact skip line",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "low-medium — a wrong skip delays grounding, a wrong run spends one spawn",
    "downstream_verification": "none for the judgment itself — the tech lens reports a gap and the contract review compensates",
    "self_correction_available": "confirm-stage (compensating checks, not a re-check)",
    "spawns_per_run": "n/a — once per full-tier spec",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Structured judgment inside a fixed method; the miss is silent (open item 2) but cheap to repair because a skipped question surfaces at the tech lens (D-003), so blast stays low and frontier is not earned.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/SKILL.md:172 — \"### The research gate (your judgment, never tooling)\"",
      "skills/spec-design/SKILL.md:176 — \"research-gate` — yours to decide, not the user's. Derive 3–6 questions\"",
      "skills/spec-design/SKILL.md:180-181 — \"research lens, spawned out-of-band (the shape span never spawns it);\"",
      "skills/spec-design/SKILL.md:188-189 — \"to justify a spawn.\"",
      "skills/spec-design/observations/open-items.md:12 — \"skip suppresses the researcher with no mechanical backstop; the\"",
      "skills/spec-design/decisions/003-researcher-gate.md:14 — \"**Cost if wrong**: a skipped question surfaces at Stage 2 — the tech\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "orchestrator",
    "lens_or_step": "constitution step (with the user; optional analyst constitution lens)",
    "what_it_does": "Once per repo, drafts three to five MUST articles with the user; may emit constitution.md so the analyst proposes articles from observed conventions.",
    "current_model": "none — the session's own model (no brief)",
    "current_effort": "none declared",
    "reasoning_depth": "medium",
    "format_precision": "medium",
    "context_volume": "low",
    "exploration_breadth": "low",
    "blast_radius": "low-medium — proposals only until the user confirms",
    "downstream_verification": "human-gate (the user confirms or rewords every article) + check.py fill",
    "self_correction_available": "confirm-stage (the user)",
    "spawns_per_run": "n/a — once per repo, not per spec",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Facilitated drafting inside a fixed procedure with a human gate on every article; once per repo, so cost is immaterial.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/SKILL.md:159 — \"Filling it is this step and no agent's: once per repo, while the\"",
      "skills/spec-design/SKILL.md:161 — \"user — their wording wins. It is due before the approve gate. Read\"",
      "skills/spec-design/references/constitution.md:15 — \"cited to repo evidence and writes nothing — they are proposals until\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "orchestrator",
    "lens_or_step": "wave dispatch (frontier loop; digest validation; --native-agents route)",
    "what_it_does": "Runs graph.py, spawns the printed payloads in one message under the right agent type, validates every returned digest against its schema and required tools, re-spawns on a refused digest, re-runs.",
    "current_model": "none — the session's own model (no brief)",
    "current_effort": "none declared",
    "reasoning_depth": "low",
    "format_precision": "medium — right type per payload, right role/variant per validation",
    "context_volume": "low",
    "exploration_breadth": "none",
    "blast_radius": "low — a wrong dispatch is refused before it is read",
    "downstream_verification": "mechanical — digests.py schema, required-tools handshake, the provenance sweep and the D-086 hold",
    "self_correction_available": "fix-rounds (re-spawn the same payload)",
    "spawns_per_run": "n/a — 4-6 spawns per full-tier spec in total",
    "recommended_model_step": "standard",
    "recommended_effort": "low",
    "rationale": "Extraction and dispatch of generated payloads; every failure is caught mechanically (heuristic 3 would permit one step cheaper), but the step shares the session with high-effort steps, so the practical lever is effort.",
    "confidence": "high",
    "evidence": [
      "skills/spec-design/SKILL.md:122 — \"The frontier is the only scheduler. Loop: run → spawn the printed\"",
      "skills/spec-design/SKILL.md:222 — \"3. Validate every returned digest against its schema before reading\"",
      "skills/spec-design/SKILL.md:233 — \"only exception). You are the sole spawner, status writer, and\"",
      "skills/spec-design/protocol/shared-protocol.md:34 — \"Every returned digest is validated against its schema\"",
      "skills/spec-design/scripts/graph.py:2468 — \"AWAITING ORCHESTRATOR: a refused digest holds \""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "orchestrator",
    "lens_or_step": "verify triage, repair routing, converge re-ground dispatch, decision propagation",
    "what_it_does": "On verify RED routes each check.py FAIL to its owning agent via --repair; dispatches the delta re-ground on a stale Baseline; on a contract-changing ruling greps the docset for retired terms and puts the hits in each repair payload.",
    "current_model": "none — the session's own model (no brief)",
    "current_effort": "none declared",
    "reasoning_depth": "low-medium",
    "format_precision": "medium",
    "context_volume": "low-medium",
    "exploration_breadth": "low — one docset",
    "blast_radius": "low",
    "downstream_verification": "mechanical — check.py re-runs after every repair",
    "self_correction_available": "fix-rounds (repair re-spawn) + confirm-stage (auditor)",
    "spawns_per_run": "n/a — 0 to n repair spawns per spec",
    "recommended_model_step": "standard",
    "recommended_effort": "low",
    "rationale": "Routing is named by the FAIL and the engine; the retired-terms grep is extraction; check.py re-runs mechanically after each repair.",
    "confidence": "high",
    "evidence": [
      "skills/spec-design/SKILL.md:141 — \"- **verify** — mechanical: the engine runs `check.py <spec-dir>`. Your\"",
      "skills/spec-design/SKILL.md:142 — \"inline fixes are limited to `check.py --fix-burndown` and\"",
      "skills/spec-design/SKILL.md:250 — \"payload as lines to remove — a repair told only the new rule leaves the\"",
      "skills/spec-design/scripts/graph.py:2242 — \"verify RED — check.py exits {n['verify']['check_rc']}; \"",
      "skills/spec-design/scripts/graph.py:3142 — \"stale — tech-spec Baseline {base[1]} != HEAD {head} \""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "orchestrator",
    "lens_or_step": "contract-review orchestration at the approve stop",
    "what_it_does": "Emits reviewer-contract.md, spawns the read-only auditor, validates its digest, gives every BLOCK an owner (repair plus one re-review, or the user's ruling), records the fingerprint, tools line, digest, findings and one ruling line per BLOCK.",
    "current_model": "none — the session's own model (no brief)",
    "current_effort": "none declared",
    "reasoning_depth": "medium",
    "format_precision": "high",
    "context_volume": "medium — one digest plus its findings",
    "exploration_breadth": "low",
    "blast_radius": "medium — a mis-recorded trio blocks approval safely; a BLOCK repaired in name only is re-reviewed once",
    "downstream_verification": "mechanical (freeze trio, auditor schema) + human gate",
    "self_correction_available": "fix-rounds (one re-review) + confirm-stage (the re-review)",
    "spawns_per_run": "n/a — 1-2 auditor spawns per approval",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "High format precision forbids economy (heuristic 2); the work is routing and verbatim record-keeping inside a fixed procedure. The judgment that matters lives in the auditor unit.",
    "confidence": "high",
    "evidence": [
      "skills/spec-design/SKILL.md:272 — \"`reviewer-contract.md` alone; spawn the read-only `spec-auditor` on\"",
      "skills/spec-design/SKILL.md:276 — \"or put it to the user, who rules it. You never rule a BLOCK away\"",
      "skills/spec-design/SKILL.md:280 — \"has no BLOCK and every remaining WARN is a ruling you can state —\"",
      "skills/spec-design/SKILL.md:283 — \"keeps one writer, freeze.py: save the review payload it will fold\"",
      "skills/spec-design/scripts/freeze.py:297 — \"if rulings < blocks:\"",
      "skills/spec-design/scripts/freeze.py:275 — \"parsed = digests.parse(\"auditor\", None, line)\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "orchestrator",
    "lens_or_step": "approve-gate presentation and freeze hand-off",
    "what_it_does": "Presents the digest and waits; on the explicit yes prints the freeze.py --approve command for the user's own terminal; on return runs freeze.py --verify and only on PASS sets Status: approved; refreshes INDEX.",
    "current_model": "none — the session's own model (no brief)",
    "current_effort": "none declared",
    "reasoning_depth": "medium",
    "format_precision": "high",
    "context_volume": "low-medium",
    "exploration_breadth": "none",
    "blast_radius": "high — the approval signature; a wrong status means an unapproved contract executing",
    "downstream_verification": "mechanical (freeze.py --verify PASS gate, check.py, the approval guard) + human gate (typed phrase, SSH signature)",
    "self_correction_available": "human-gate only (re-approval with --force)",
    "spawns_per_run": "n/a — once per approval",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Heuristic 4: an irreversible action needs at least standard plus medium effort; the human gate lowers but does not remove it. The mechanical parts are tripwires; the non-answer rule is prose-held.",
    "confidence": "high",
    "evidence": [
      "skills/spec-design/SKILL.md:292 — \"4. **Present** the digest — review findings and rulings, approach,\"",
      "skills/spec-design/SKILL.md:293 — \"phase/task counts, burndown, check.py WARN lines, every D-### so\"",
      "skills/spec-design/SKILL.md:298 — \"yourself. An approval is a signature: `--approve` validates the\"",
      "skills/spec-design/SKILL.md:313 — \"returns, run `scripts/freeze.py <spec-dir> --verify`; only on `PASS`\"",
      "skills/spec-design/SKILL.md:320 — \"A non-answer ends the turn — never adopt approval or progress the\"",
      "skills/spec-design/observations/rule-ledger.md:24 — \"Held by machinery: 7 of 12.\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "orchestrator",
    "lens_or_step": "fast-mode inline execute (boundary: spec-build span)",
    "what_it_does": "Not a spec-design step: Mode: fast makes the spec-build session implement each task itself under the developer brief at Tier: tiny. In this skill only the frozen header choice at drafting is in scope.",
    "current_model": "none — the session's own model",
    "current_effort": "none declared",
    "reasoning_depth": "n/a",
    "format_precision": "n/a",
    "context_volume": "n/a",
    "exploration_breadth": "n/a",
    "blast_radius": "n/a in this skill",
    "downstream_verification": "n/a in this skill",
    "self_correction_available": "n/a in this skill",
    "spawns_per_run": "0 in this skill — no developer is ever spawned from here",
    "recommended_model_step": "n/a — score under spec-build's developer units",
    "recommended_effort": "n/a — score under spec-build",
    "rationale": "spec-design never implements (SKILL.md:22) and never spawns an implementer (SKILL.md:328-329); the fast-mode header decision is covered by the draft-spec.md unit.",
    "confidence": "high",
    "evidence": [
      "skills/spec-design/references/sizing.md:31 — \"**`Mode: fast`** (tiny only) — the session implements the tasks\"",
      "skills/spec-design/decisions/066-fast-mode-inline-execute.md:13 — \"`mark.py claim` line, but tells the session to implement each payload\"",
      "skills/spec-design/SKILL.md:22 — \"`/spec-build <name>`; this skill never implements, never commits.\"",
      "skills/spec-design/SKILL.md:327 — \"the auditor reads the one-file contract and the record carries no\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "analyst",
    "lens_or_step": "survey lens (retired by D-063)",
    "what_it_does": "No longer a unit: the survey node and survey.md are retired and the grep-and-paste grounding moved to the architect's tech lens (model: inherit).",
    "current_model": "n/a — the lens does not ship in this skill",
    "current_effort": "n/a",
    "reasoning_depth": "n/a",
    "format_precision": "n/a",
    "context_volume": "n/a",
    "exploration_breadth": "n/a",
    "blast_radius": "n/a",
    "downstream_verification": "n/a",
    "self_correction_available": "n/a",
    "spawns_per_run": "0",
    "recommended_model_step": "n/a — retired by D-063",
    "recommended_effort": "n/a",
    "rationale": "D-012's 'most mechanical role' no longer exists; its cheap-tier rationale now attaches to the architect tech lens, which is on the standard step.",
    "confidence": "high",
    "evidence": [
      "skills/spec-design/decisions/063-code-state-folds-into-tech-and-tasks-own-every-tc.md:17 — \"1. **The survey node and survey.md are retired.** The tech lens grounds\"",
      "skills/spec-design/decisions/063-code-state-folds-into-tech-and-tasks-own-every-tc.md:25 — \"(the renamed self-check) exits 0. The analyst keeps the intent,\"",
      "skills/spec-design/agents/analyst.md:46 — \"The payload carries exactly one lens section from\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "analyst",
    "lens_or_step": "research lens (web)",
    "what_it_does": "Answers 3-6 web research questions into tech-spec.md Questions & options: one sourced block per question, then an options summary with trade-offs and no recommendation.",
    "current_model": "sonnet (economy)",
    "current_effort": "none",
    "reasoning_depth": "medium",
    "format_precision": "medium",
    "context_volume": "low-medium — small payload plus fetched sources",
    "exploration_breadth": "high — web",
    "blast_radius": "medium — informs the design choice in a docset code is later built from",
    "downstream_verification": "none for content — the digest grammar checks shape only; no script verifies a URL or a claim",
    "self_correction_available": "none — the research node's digest is never held (D-086 decision 5)",
    "spawns_per_run": "0-1 — conditional on the research gate; 0 at Tier: tiny",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Deviation from D-012: the survey spawn that carried its cost argument is retired, so at most one conditional spawn per run carries the saving; no mechanical mitigation exists for this lens (D-012's belonged to the surveyor) and the digest is never held; the architect is barred from the web, so this is the only external-evidence channel into the design. Medium reasoning, medium blast, silent miss — standard, not frontier.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/agents/analyst.md:13 — \"model: sonnet\"",
      "skills/spec-design/agents/analyst.md:73 — \"Breadth first per question, then narrow to the 2–3 sources that\"",
      "skills/spec-design/agents/analyst.md:99 — \"- Research lens: options and trade-offs only; choosing is the architect's job\"",
      "skills/spec-design/protocol/lenses.md:28 — \"**confidence** (high/med/low).\"",
      "skills/spec-design/agents/architect.md:42 — \"You hold no WebSearch/WebFetch on purpose: every alternative traces to a\"",
      "skills/spec-design/decisions/012-omp-model-tiering.md:46 — \"reasoning tier but still real judgment about source relevance), full\"",
      "skills/spec-design/decisions/012-omp-model-tiering.md:16 — \"research spawn — mechanical grep-and-paste evidence gathering and\"",
      "skills/spec-design/decisions/086-a-refused-digest-holds-its-node.md:52 — \"research node never reaches the frontier, its gate being the\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "analyst",
    "lens_or_step": "constitution lens",
    "what_it_does": "Reads what the repo says about itself, probes four convention areas, proposes three to five MUST-strength articles each cited to verbatim evidence, and writes nothing.",
    "current_model": "sonnet (economy)",
    "current_effort": "none",
    "reasoning_depth": "medium",
    "format_precision": "medium",
    "context_volume": "low-medium",
    "exploration_breadth": "medium — repo convention files, four areas",
    "blast_radius": "low — proposals until the user confirms",
    "downstream_verification": "human-gate (every article) + digest schema (count vs listed proposals)",
    "self_correction_available": "confirm-stage (the user)",
    "spawns_per_run": "0-1 per repo",
    "recommended_model_step": "economy",
    "recommended_effort": "medium",
    "rationale": "Induction from evidence with counter-example counts is medium reasoning, but every article passes a human gate (heuristic 3 permits one step cheaper, biased to recall). Induction is not extraction, so effort low is not advised. This is today's tier.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/protocol/lenses.md:44 — \"**Writes**: nothing — the one lens whose reply is the deliverable.\"",
      "skills/spec-design/protocol/lenses.md:60 — \"3. Propose three to five articles, at most seven: each a MUST-strength\"",
      "skills/spec-design/protocol/lenses.md:63 — \"with its counts, never rounded up to a rule; a preference with no\"",
      "skills/spec-design/references/constitution.md:16 — \"the user confirms them. It is due\"",
      "skills/spec-design/scripts/digests.py:208 — \"LISTED = {\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "architect",
    "lens_or_step": "tech lens (incl. converge delta re-ground repair)",
    "what_it_does": "Grounds every FR/NFR in the code (Code state: evidence/status/verify/gap), audits the touched architecture and blast radius, chooses the approach with sourced rejections, writes interfaces, quality/threats/rollback, the code guide and D-###s; root-cause analysis for bugfix/hotfix.",
    "current_model": "inherit (standard)",
    "current_effort": "none",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "high — one item per requirement plus the repo",
    "exploration_breadth": "high — whole repo, test-tree sweeps",
    "blast_radius": "high — the evidence baseline plan, tasks and the contract review all judge against",
    "downstream_verification": "mechanical (check.py --code-state-only, full check.py) + confirm-stage (auditor) + human gate",
    "self_correction_available": "fix-rounds (repair re-spawn) + confirm-stage",
    "spawns_per_run": "1 per spec (merged at Effort: standard, own spawn at large) + repairs",
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "Open-ended design, threat modelling and root-cause diagnosis at high format precision. Blast is high but the check is mechanical plus a confirm-stage, so heuristic 1 keeps it at standard. The grounding half alone would be economy work (D-012's retired surveyor) but no lens split separates it from the design half.",
    "confidence": "medium-high",
    "evidence": [
      "skills/spec-design/agents/architect.md:13 — \"model: inherit\"",
      "skills/spec-design/agents/architect.md:60 — \"1. **Statuses come only from tech-spec.md § Code state.** Never infer\"",
      "skills/spec-design/protocol/lenses.md:92 — \"1. **Ground first — § Code state.** One item per FR/applicable NFR:\"",
      "skills/spec-design/protocol/lenses.md:136 — \"table MUST also sweep the test tree for that API and classify the\"",
      "skills/spec-design/protocol/lenses.md:160 — \"migration / secrets / privileged operation → compact threat model\"",
      "skills/spec-design/protocol/lenses.md:171 — \"**Parser-exact**: D-### decisions are `### D-###:` headings — a\"",
      "skills/spec-design/scripts/check.py:425 — \"def evidence_findings(state: str, repo_root: Path) -> tuple[list[str], list[str]]:\"",
      "skills/spec-design/agents/auditor.md:55 — \"judge every status and claim against it, never against the docs'\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "architect",
    "lens_or_step": "plan lens",
    "what_it_does": "Groups requirements into demoable milestones, derives the dependency graph, writes the parallelization map, defines observable checkpoints, sizes milestones, writes the Rollout section.",
    "current_model": "inherit (standard)",
    "current_effort": "none",
    "reasoning_depth": "medium",
    "format_precision": "medium",
    "context_volume": "medium — two authored docs",
    "exploration_breadth": "low-medium — coupling checks",
    "blast_radius": "medium — ordering and parallelism shape the execute waves",
    "downstream_verification": "mechanical (check.py) + confirm-stage (auditor: over-build, rollout disagreement) + human gate",
    "self_correction_available": "fix-rounds (repair) + confirm-stage",
    "spawns_per_run": "1 per spec (merged at Effort: standard, own spawn at large) + repairs",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "Sequencing and a parallelization proof are design judgement inside a fixed method over two finished docs. Blast is medium and both check.py and the auditor re-check it. At Effort: standard this lens never runs alone — the merged spawn carries it.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/protocol/lenses.md:192 — \"2. Group FRs/applicable NFRs into milestones — each demoable at its\"",
      "skills/spec-design/protocol/lenses.md:198 — \"4. Write the **parallelization map** — the user-critical part.\"",
      "skills/spec-design/protocol/lenses.md:219 — \"milestones and ordering only; no inventing code state — a Code state\"",
      "skills/spec-design/agents/auditor.md:78 — \"- **Rollout disagreement** — plan.md `### Rollout` contradicting\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "architect",
    "lens_or_step": "merged tech+plan spawn (Effort: standard, the template default)",
    "what_it_does": "ONE designer.md payload with the architect brief once and the tech then plan lenses; the spawn writes tech-spec.md then plan.md in a single context.",
    "current_model": "inherit (standard)",
    "current_effort": "none",
    "reasoning_depth": "high",
    "format_precision": "high",
    "context_volume": "high — the largest single authoring context in the shape span (about 309 lines of instructions plus the repo)",
    "exploration_breadth": "high",
    "blast_radius": "high — as the tech lens",
    "downstream_verification": "as the tech lens: mechanical + auditor confirm-stage + human gate",
    "self_correction_available": "as the tech lens",
    "spawns_per_run": "1 per spec at Effort: standard",
    "recommended_model_step": "standard",
    "recommended_effort": "high",
    "rationale": "One spawn, one brief, one setting: the merged spawn must carry the maximum of its two lenses, so its cost-first variant cannot drop below the tech half. It is also where context pressure is highest, the one place a quality-first frontier step plausibly pays in authoring.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/references/sizing.md:21 — \"**`Effort: standard`** (the template default) — one merged architect\"",
      "skills/spec-design/scripts/graph.py:1502 — \"[AGENT_BRIEFS[n][2] for n in (\"tech\", \"plan\")]\"",
      "skills/spec-design/tests/test_graph.py:2642 — \"def test_standard_collapses_the_design_wave_to_designer_plus_qa(self):\"",
      "skills/spec-design/decisions/063-code-state-folds-into-tech-and-tasks-own-every-tc.md:29 — \"verify waits for all four. At Effort: standard one merged architect\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "architect",
    "lens_or_step": "tasks lens",
    "what_it_does": "Turns plan phases into commit-sized T### entries; gives every TC one owner; chains tasks that must compile together naming the consumed interface; sets statuses only from Code state; computes the burndown; clears every FAIL task.md can fix.",
    "current_model": "inherit (standard)",
    "current_effort": "none",
    "reasoning_depth": "medium",
    "format_precision": "high",
    "context_volume": "high — four authored docs",
    "exploration_breadth": "low — the docset; files named come from the Code guide",
    "blast_radius": "high — each entry is the only contract an implementer ever sees",
    "downstream_verification": "mechanical (check.py arithmetic, ownership, dependency and overlap checks) + confirm-stage (auditor) + human gate; chain completeness and commit size are not mechanically checked",
    "self_correction_available": "fix-rounds (repair) + confirm-stage",
    "spawns_per_run": "1 per spec + repairs",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "D-012's rule holds verbatim: high format precision means at least standard, never economy. D-016 tiered the task-breaker down on check.py's strength and D-036 folded that away; since D-062/D-063 the lens also carries interface contracts between tasks that no script checks, so reasoning is medium.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/protocol/lenses.md:237 — \"3a. **A task owns the tests that prove it.** Every TC in test.md gets\"",
      "skills/spec-design/protocol/lenses.md:252 — \"3b. **Chain what must compile together.** A task that adds a type,\"",
      "skills/spec-design/protocol/lenses.md:264 — \"file formats — implementers see only their own task entry, so the\"",
      "skills/spec-design/protocol/lenses.md:270 — \"6. Compute the burndown table from the actual checkboxes (check.py\"",
      "skills/spec-design/scripts/check.py:1781 — \"traceability: {tc} has no owning task (`Proves: {tc}`) and is \"",
      "skills/spec-design/decisions/036-five-archetypes-lens-payloads.md:21 — \"noticed. Tier note: task-breaker's cheap tier folds into designer\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "tester",
    "lens_or_step": "qa lens (test.md authoring, implementation-blind)",
    "what_it_does": "Writes black-box TCs from spec.md alone: Given/When/Then with a runnable pass condition per FR/applicable NFR, boundary, property-based, abuse and standing regression cases, the coverage matrix; keys on the work Type.",
    "current_model": "inherit (standard)",
    "current_effort": "none",
    "reasoning_depth": "medium",
    "format_precision": "high",
    "context_volume": "low — one doc",
    "exploration_breadth": "low — one named file; no code",
    "blast_radius": "medium — a drifted heading or a vacuous TC is a false green at delivery",
    "downstream_verification": "mechanical for shape (check.py labels only) + confirm-stage (auditor: test deception; tasks lens: ownership) + human gate",
    "self_correction_available": "fix-rounds (repair qa) + confirm-stage",
    "spawns_per_run": "1 per spec + repairs",
    "recommended_model_step": "standard",
    "recommended_effort": "medium",
    "rationale": "High format precision means at least standard (heuristic 2): a renamed heading silently reclassifies every TC as manual. Case design inside the kit's most enumerated method is medium reasoning, top of the band; the boundary and abuse steps push it. Economy is the one step the evidence rules out.",
    "confidence": "medium",
    "evidence": [
      "skills/spec-design/agents/tester.md:11 — \"model: inherit\"",
      "skills/spec-design/agents/tester.md:50 — \"4. Boundary cases per story: the empty input, the concurrent access, the\"",
      "skills/spec-design/agents/tester.md:108 — \"the DoD proof gate can vacuously pass on zero auto TCs (a false green). The\"",
      "skills/spec-design/agents/tester.md:145 — \"- **Never read tech-spec.md, plan.md, or task.md** — in a wave or a\"",
      "skills/spec-design/scripts/check.py:1816 — \"TC structural shape: presence of the four labels only — vacuousness\"",
      "skills/spec-design/decisions/064-qa-stays-its-own-spawn-at-standard.md:25 — \"who also wrote the plan tends to test the design back to itself. A\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "auditor",
    "lens_or_step": "contract mode (the approve gate; spawned by spec-design)",
    "what_it_does": "Reads the docset plus the constitution and judges it against tech-spec.md Code state for checks 3-6 plus untestable requirements, wording drift, missing threat model, missing UX, rollout disagreement, unpreserved behavior; returns numbered verbatim-quoted findings and writes nothing.",
    "current_model": "inherit (standard)",
    "current_effort": "none",
    "reasoning_depth": "high",
    "format_precision": "medium-high — digest counts read against the listed findings; one ruling per BLOCK downstream",
    "context_volume": "high — the whole docset",
    "exploration_breadth": "low-medium — named files; Grep at tiny tier",
    "blast_radius": "high — the last automated check before the approval signature; what check.py structurally cannot see",
    "downstream_verification": "mechanical for shape only (digest schema, freeze trio) + human gate; recall is never re-checked",
    "self_correction_available": "none for recall — nothing re-checks the checker",
    "spawns_per_run": "1 + at most 1 re-review per approval (+1 per re-approval)",
    "recommended_model_step": "frontier",
    "recommended_effort": "high",
    "rationale": "The one unit here meeting every frontier clause: high adversarial reasoning, high blast, a recall miss nothing re-checks, and only 1-2 spawns per approval, the cheapest place to spend a step. D-016 locked it at inherit and never considered stepping up. The E8 evidence predates the current brief (auditor.md last changed 2026-11-23). Carrier gap: spec-design has no engine way to express a frontier step (no Model: line, no {model} token).",
    "confidence": "medium-high",
    "evidence": [
      "skills/spec-design/agents/auditor.md:13 — \"model: inherit\"",
      "skills/spec-design/agents/auditor.md:27 — \"**Mission**: Hunt what the mechanical checker (`scripts/check.py`)\"",
      "skills/spec-design/agents/auditor.md:4 — \"Adversarial review agent in two modes. Contract mode (spec-design, before\"",
      "skills/spec-design/agents/auditor.md:135 — \"- Unsure between BLOCK and WARN? Choose WARN and say why\"",
      "skills/spec-design/decisions/016-round-one-cheap-tier.md:15 — \"`spec-reviewer` stays locked at `inherit` — adversarial judgment is the\"",
      "skills/spec-design/decisions/016-round-one-cheap-tier.md:17 — \"nothing re-checks the checker) — and the lock test narrows to reviewer\"",
      "skills/spec-design/decisions/043-contract-review-at-approve.md:3 — \"- **Context**: check.py cannot see vacuous test cases, over-promised\"",
      "skills/spec-design/evals/results/2026-10-27-e8.md:16 — \"the read-only reviewer produced BLOCK 1 · WARN 1 · NIT 0; the BLOCK was repaired\""
    ]
  },
  {
    "skill": "spec-design",
    "unit": "auditor",
    "lens_or_step": "implementation-diff mode (boundary: spawned by spec-build; scored for coupling)",
    "what_it_does": "Reads reviewer-diff.patch against task.md, tech-spec.md, test.md and the constitution for all seven checks before tick/delivery; spec-build spawns it, but the brief is byte-shared with this skill so a model line change lands on both modes.",
    "current_model": "inherit (standard)",
    "current_effort": "none",
    "reasoning_depth": "high",
    "format_precision": "medium-high",
    "context_volume": "high — the final diff plus four docs",
    "exploration_breadth": "medium — the diff and the untracked files it names",
    "blast_radius": "high — code that lands in a commit",
    "downstream_verification": "mechanical proofs for behaviour + human gate (tick-commit); deception and over-build are not re-checked",
    "self_correction_available": "confirm-stage (re-review) + human gate",
    "spawns_per_run": "1 + re-reviews per delivery (spec-build span)",
    "recommended_model_step": "frontier",
    "recommended_effort": "high",
    "rationale": "Same brief and same criteria as contract mode, at higher blast (code in a commit); spec-build's report owns the evidence. Recorded here because any model change on agents/auditor.md applies to both modes.",
    "confidence": "low",
    "evidence": [
      "skills/spec-design/agents/auditor.md:5 — \"the approve gate) reads the docset against tech-spec.md § Code state; implementation-diff\"",
      "skills/spec-design/agents/auditor.md:11 — \"the entire deliverable. Spawned only by the spec-design or spec-build\"",
      "tools/tests/test_parity.py:58 — \"def test_shared_briefs_identical_across_the_trio(self):\""
    ]
  }
]
```

## 5. Pinning surface for this skill

**A. Tests that trip on any `model:` / `effort:` change to `agents/analyst.md`, `architect.md`, `tester.md` or `auditor.md`**

| path | what it pins | trips when |
|---|---|---|
| `tools/tests/test_omp_defs.py:97-102` `ModelTierTests::test_tiered_set_matches_decisions_012_and_016` | the tiered set is exactly `{spec-analyst, spec-developer}` | analyst leaves `sonnet`, or architect/tester/auditor leaves `inherit` |
| `tools/tests/test_omp_defs.py:104-110` `test_model_alias_is_quoted` | the analyst renders `model: "@smol"` | analyst's model becomes `inherit` (no line to read) |
| `tools/tests/test_omp_defs.py:112-115` `test_non_tiered_roles_have_no_model_line` | auditor, architect, tester render with no `model:` | any of the three gets a non-inherit model |
| `tools/tests/test_omp_defs.py:117-125` `test_thinking_level_unaffected_by_model_tier` | "no archetype carries `effort:`" — no `thinking-level:` line for analyst, developer, architect, tester, auditor | any brief gains `effort: low`. An `effort: medium`/`high` line would NOT trip it and would be inert (`tools/omp-defs.py:136`) |
| `tools/tests/test_agent_defs.py:192-200` `DroidDefsTests::test_names_valid_and_model_inherits` | every droid def carries `model: inherit` | never — the generator forces the value (`tools/agent-defs.py:169`), so a brief-level step never reaches Droid |
| `tools/tests/test_agent_defs.py:239-249` `KiloDefsTests::test_model_omitted_and_body_verbatim` | no `model:` in kilo defs; body byte-verbatim | body edits only |

**B. Byte-sharing pins (a change must land in every copy in the same commit)**

| path | what it pins |
|---|---|
| `tools/tests/test_parity.py:39-47` `ArchetypeParityTests.SHIPPED`, `:58-65` `test_shared_briefs_identical_across_the_trio` | `agents/analyst.md` identical in spec-define and spec-design; `agents/auditor.md` identical in spec-design and spec-build |
| `skills/spec-design/decisions/044-span-scoped-archetypes.md` | the rule behind it: "A brief shipped by two skills stays byte-identical, pinned by `tools/tests/test_parity.py`" |

**C. Engine pins on the value `inherit` (spec-design's own suite — they read the brief, so they follow a frontmatter change)**

| path | what it pins |
|---|---|
| `skills/spec-design/tests/test_graph.py:1789-1790` | `--model inherit` for the tech and qa runner lines (architect, tester briefs) |
| `skills/spec-design/tests/test_graph.py:3059-3076` | the ledger `wave` rows for `tech` and `qa` carry `"model": "inherit"` |
| `skills/spec-design/tests/test_graph.py:3106-3129`, `:3186-3190` | the `digest` / `capability_missing` rows and the provenance line carry `model inherit` for the `tech` stem |
| `skills/spec-design/tests/test_graph.py:1534-1540` | the payload embeds the brief body verbatim and never the frontmatter — frontmatter edits are invisible to it; any body edit must keep the body contiguous |
| `skills/spec-design/tests/test_graph.py:2642`, `:2695` | the standard/large wave shape (who is spawned) — relevant only if a recommendation changes spawning, not a line |
| `skills/spec-design/tests/test_digests.py:382` | a provenance fixture with `model sonnet` — documents `sonnet` as a legal ledger value; does not trip |

**D. Generated surfaces (regenerate-only: `python3 tools/drift-check.py`, `bash tools/sync.sh` then `bash tools/sync.sh --check`)**

- root `agents/*.md` — byte-verbatim brief copies including frontmatter (agy personas; `tools/agent-defs.py --target agy`; drift-check `personas`).
- installed omp defs `~/.omp/agent/agents/spec-{analyst,architect,tester,auditor}.md` — `model: "@smol"` / `thinking-level: low` (`tools/omp-defs.py:129-137`).
- installed Claude agents — the brief as-is.
- NOT affected: SKILL.md's generated node table and spawn table carry no model/effort column (`skills/spec-design/scripts/contract.py:123-142`); `plugin.json`/`marketplace.json` carry no model field (`tools/plugin-manifest.py:49` — "only. SKILL.md carries no tools/model/effort fields, so this is").

**E. ADRs (append-only — a change is a new D-###, never an edit; the next free number per `skills/spec-design/decisions/INDEX.md`)** — all under
`skills/spec-design/decisions/`:

`012-omp-model-tiering.md` (the tiering itself), `016-round-one-cheap-tier.md:15-17` (reviewer locked at inherit), `036-five-archetypes-lens-payloads.md:21-22` (cheap tier folded into designer), `044-span-scoped-archetypes.md`, `063-code-state-folds-into-tech-and-tasks-own-every-tc.md:17` (survey retired; the analyst keeps intent/research/constitution), `064-qa-stays-its-own-spawn-at-standard.md`, `066-fast-mode-inline-execute.md`, `068-round-4-payload-carries-the-model-step.md:35` ("No model id, no frontier change"), `070-tier-is-the-contract-tier-alone.md:17` (a model's strength is a model step), `087-the-model-step-is-honored-or-refused-by-a-headless-run.md` (the `{model}` carrier), `075-run-ledger-and-provenance-lines.md:78` (the ledger `model` field "describe[s] the request, not the model a harness resolved"), `015-harness-support-model.md:18` and `017-droid-spec-mission-modes.md:11` (Droid: "Task `complexity`"), `003-researcher-gate.md:9` ("a researcher costs a full spawn (≈15× a solo pass)"), `006-parallel-by-default.md`.

**F. Vocabulary, facts and rubric that cite the above**

- `GLOSSARY.md:45-46` — the `contract tier` and `model step` rows.
- `HARNESS-FACTS.md:34`, `:36`, `:52`, `:63` — facts naming D-012/D-016 and the test names in A; `:70-78` — open assumptions on spawn-time model overrides per harness; `:85` — the open assumption that the ledger's `model` is the request, never the answering model.
- `tools/grade.py:70-76` — G6 `HARDCODED_MODEL`: `sonnet` is the one exempt name; a new ladder alias (`haiku`, `opus`, …) trips it.
- `rules/agent-limits.md:20-22` — the fix-round model step; injected into spec-build's developer and spec-review's fixer only. `rules/engineering-rules.md` says nothing about models or effort.

**G. Harness-specific notes on models, effort and thinking (from the briefs, SKILL.md, references and the generators)**

- **omp**: `model: sonnet` → `model: "@smol"`; `effort: low` → `thinking-level: low`; every other effort value is dropped (`tools/omp-defs.py:129-137`). The tier "never sets thinking depth" (`tools/tests/test_omp_defs.py:118-121`).
- **Factory Droid**: defs force `model: inherit`; "model steps belong on the Task call (complexity), not the def" (`tools/agent-defs.py:28-29`); D-017: "Task `complexity` mirrors the briefs' `model:` frontmatter (the D-016 cheap tier maps to `light`)". No effort carrier.
- **Kilo / opencode**: model omitted — the agent inherits the session default (`tools/agent-defs.py:18`, `:44`). No effort carrier.
- **agy**: byte-verbatim persona, so `model: sonnet` is honored as written.
- **zcode**: no registered agents; the brief rides in the payload with its frontmatter stripped (`skills/spec-design/scripts/graph.py:871`), so neither `model:` nor `effort:` has any effect.
- **Claude Code**: frontmatter installed as-is; whether a spawn can override a registered type's model is unverified (`HARNESS-FACTS.md:70`).
- No brief, SKILL.md or reference in this skill states an effort or thinking level; the only effort vocabulary is the `**Effort**` *tier* (`standard`/`large`), which changes who is spawned, not how hard anyone thinks (`skills/spec-design/references/sizing.md:21-30`).
- **[observation]** `references/droid-modes.md`, named by `decisions/017-droid-spec-mission-modes.md:16` and `HARNESS-FACTS.md:36`, `:65`, exists nowhere in the tree (repo-wide search finds only those citing sites) — a stale pointer.

### Findings that most affect a decision

1. **The tiered brief covers almost nothing here.** `model: sonnet` on the analyst applies to ≤1
   conditional spawn per run (research) and ≤1 per repo (constitution); the surveyor that carried
   D-012's cost argument was retired by D-063. The saving is negligible while the research lens is a
   silent-miss unit: nothing verifies a source, its digest is never held, and the architect is barred
   from the web.
2. **Contract-mode audit is the one frontier-grade unit and has no carrier.** It meets every clause
   (high adversarial reasoning, high blast, "nothing re-checks the checker", 1–2 spawns per approval).
   But `model:` is per brief and shared with spec-build's implementation-diff mode, and spec-design
   cannot emit a `Model:` line or `<model>+1` (`model_step()` is execute-only). A frontier step there
   needs either a spawn-time choice by the orchestrator (per harness; Droid: `complexity: heavy`) or a
   new ADR plus an engine carrier, and it must be decided jointly with spec-build.
3. **Nothing recorded can discriminate models.** All five eval results (`skills/spec-design/evals/results/2026-10-27-*.md`,
   last touched 2026-11-11) describe a `surveyor` wave and `freeze.py --record` — a surface D-063
   (2026-11-23) and D-050/D-071 retired; they ran with "each inline agent"
   (`skills/spec-design/evals/results/2026-10-27-e1.md:16`) and name no model; the ledger records the request, not the
   answering model (`HARNESS-FACTS.md:85`). Every recommendation above is rubric-derived, not measured.
