# Design decisions — landing the model-step / effort matrix and fixing the open items

_Orchestrator's synthesis of Wave A (a1-tooling, a2-carriers, a3-conventions, a4-harness-grammar, a5-behaviour) and readiness r1, 2026-12-02. This file is the seed of `architecture.md` and `features.json`. Repo: /Users/lnmtan/Projects/others/SpecDevKit at HEAD 66610a0._

## 0. User decisions (binding)
- Scope: all four groups — kit landing, kit behaviour changes, working papers, per-harness docs re-check (done by a4).
- Droid: probe first; save the tier block to `~/.factory/settings.json` only if the probe passes (backup first).
- Commits: feature branch, one commit per task, no push.
- Evals: staled results removed per spec-design D-067; re-record later.
- Posture: quality-first column of `plans/model-effort-matrix.md` § 1. Vocabulary: step economy / standard / step-up; effort low / medium / high (reasoning effort, never the `**Effort**` agent-count tier).

## 1. Brief grammar (candidate C, a4 § 2.5)
- `model:` keeps exactly `inherit` | `sonnet` (every harness accepts these; Droid's Claude-import maps `sonnet` → inherit on a GLM-only machine).
- New independent key `model-step: step-up` — valid only beside `model: inherit`; the pair with `sonnet` is refused. Meaning: one model step above the brief's own model (GLOSSARY :46 "a step relative to the brief's own model, never a model id").
- `effort: low | medium | high` — reasoning effort, an independent line on every brief.
- Allow-list is exact (case-sensitive); refusal names the file and the token.

## 2. Rendering per sync.sh target (a4 § 2.4, a1 § D)
| Target | inherit | sonnet | model-step: step-up | effort low/medium/high | unknown token |
|---|---|---|---|---|---|
| omp (`tools/omp-defs.py`) | no model line | `model: "@smol"` | `model: "@slow"` (quoted) | `thinking-level: <same>` (medium/high new) | `sys.exit` non-zero → sync preflight "PREFLIGHT FAILED — nothing was written" |
| droid (`agent-defs.py --target droid`) | `model: inherit` | `model: inherit` | `model: inherit` (step rides Task `complexity`) | omitted, one stdout notice | refuse |
| opencode | no model line | no model line | omitted + notice | omitted | refuse |
| kilo | no model line | no model line | omitted + notice; never forwarded (Kilo passes unknown keys to the provider, K2) | omitted | refuse |
| claude (byte-copy) | carries | carries | carries verbatim (inert: Claude ignores unknown fields, C3) | carries (honoured, C2) | gate = omp preflight + grade.py |
| agy (byte-copy to root `agents/`) | carries | carries | carries (inert unverified → HARNESS-FACTS assumption) | carries (no field, inert) | same |

## 3. Gates and where refusal lives
- One shared stdlib module `tools/brief_grammar.py`: the allow-lists, `validate(fields, path)` (returns a list of problems), `step_of(fields)` (economy|standard|step-up) and `effort_of(fields)`. Imported by `tools/omp-defs.py`, `tools/agent-defs.py`, `tools/grade.py`.
- `parse()` in both generators stays total (it runs at test import); validation runs in `render()`/the staging loop before any write (`omp-defs.py:203-206`, `agent-defs.py:243-251`), via `sys.exit(msg)`.
- `tools/grade.py`: `HARDCODED_MODEL` unchanged; add the positive allow-list as a reported penalty (A3 "grammar" item) with a `miss` fixture `model: inherit+1`; `main` still returns 0 (a penalty, not a gate). The hard gate for byte-copy targets is omp-defs' preflight (sync.sh runs it unconditionally before the Claude/agy copies).
- Skill scripts do NOT import `tools/` (skills ship alone): each reads frontmatter with its own reader (`specstate.brief_model` grows a sibling for `model-step`/`effort`); a tools test pins that the skill-side readers agree with `brief_grammar.py` on all 15 briefs.

## 4. Payload carrier — universal pair (a2 Q1, Q2, Q7, Q8)
- Every spawned payload carries two harness-neutral header lines: `- Model step: <economy|standard|step-up>` and `- Reasoning effort: <low|medium|high>`. The bare `Effort:` head is taken by the agent-count tier (`graph.py:1297`) and is never reused.
- The existing round-4 `- Model:` sentence (`MODEL_STEP_LINE`, D-068/D-087, pinned verbatim) stays; round 4's pair reads `step-up` / `high`.
- graph.py (`build_payload :1686-1796`, master + parity replicas): the pair goes in the header block after `- skill_dir` (`:1743`) and before `- Model:` (`:1744-1745`), as `- ` bullets (PayloadHandshakeTests `test_graph.py:3396-3405` allow `- ` lines above TOOLS_ASK). The `wave` ledger row reads the same values. `substitute()` gains `{effort}` beside `{model}`; `{model}` keeps `payload_model()` (`<brief model>[+1]`).
- Value source (a2 Q2 → option a + brief): default = the brief's frontmatter (`model:`, `model-step:`, `effort:`); exceptions = one table per builder keyed by node / ask kind / lens, e.g. graph.py `MODEL_STEPS` beside `AGENT_BRIEFS :433-440` keyed by node name (`intent`, `research`, `constitution`, `tech`, `design`, `plan`, `qa`, `tasks`, `approve`, `execute` + fix round, `tick-commit`), replicated by parity. A test pins table-vs-brief agreement wherever no exception is declared, and every exception cites its ADR.
- spec-review (`_render_ask :2329-2337`): the pair is line 2–3 of every ask (TOOLS_ASK stays line 1 exactly once, `test_every_ask_opens_with_the_tools_ask :832-846`); values from a table keyed by ask kind and, for `review`, by `ctx["lens"]["label"]`. No new `O systems` key (closed-set pin `:1010-1013`); brief bodies untouched (byte-verbatim pin `:997-1008`).
- spec-ship / spec-release / spec-discover ship no builder: the contract lists (`contracts/run.md`) gain the pair as items right after the `Mode:` line (ship `:115-131`), as the first input (release `:122-129` + brief `## Inputs`), and as item 1 (discover `:23-56`); each suite gains a test pinning the contract text.
- Inline routes (fast mode, no-spawn harness): the tier file says a step-up role run inline needs a step-up session (`§ 4 item 9` of the report).

## 5. Ledger (a2 § B, Q5, Q6, Q10)
- Two new `LEDGER_FIELDS`, slotted right after `model`: `model_step` (`economy|standard|step-up`) and `reasoning_effort` (`low|medium|high`). They record the *request* (the answered model stays `model-scorecard` Q1's question).
- Rows: `wave` (graph.py `:1964-1970`), `claim` (mark.py `:488-497`, value source = the wave row for that payload file), `digest` (through the sweep's `facts`, `specstate.py:1184-1188`, so `retro.py :122-144` can show them). `land`/`fail`/`release` rows: unchanged. Provenance line: unchanged (closed grammar, `:1026-1027`).
- ADRs: spec-design (amends D-075 d1–d2), spec-build (amends D-055 d1, d2, d7; claim row; retro columns), spec-define adopts (one line, D-025 pattern). Parity replicas via `tools/parity.py`. Pins: `test_mark.py:1062-670, :1088-1101, :1168-1192`; `test_execute_gates.py:1315-1333, :1394-1396, :1418-1422, :1504-1505`; `test_graph.py:3068-3076, :3119-3126, :3183-3191`.

## 6. The assignment (quality-first) as brief lines and exceptions
| Brief (copies) | model | model-step | effort | exceptions carried by the payload line |
|---|---|---|---|---|
| spec-analyst (spec-define, spec-design) | inherit (was sonnet) | — | high | intent → medium; constitution → medium; research → high (= brief) |
| spec-architect | inherit | — | high | none (tech, merged tech+plan, plan, tasks all high) |
| spec-tester | inherit | — | high | none |
| spec-auditor (spec-design, spec-build) | inherit | step-up | high | none (contract and implementation-diff both step-up) |
| spec-developer | inherit (was sonnet) | — | high | rounds 1–3 standard/high; round 4 step-up/high (existing `model_step(item)`) |
| spec-panelist | inherit | — | high | none (three lenses) |
| spec-review-scout | sonnet (was inherit) | — | medium | none |
| spec-review-correctness | inherit | step-up | high | light-form (spec-build) same; fast-mode `general` and `fix-review` asks step-up/high via the ask line |
| spec-review-security | inherit | step-up | high | light-form same |
| spec-review-quality | inherit | — | high | lens standard/high; triage, final, loop-final step-up/high; crosslens standard/medium |
| spec-review-fixer | inherit | — | high | none |
| spec-review-confirmer | inherit | — | high | none |
| spec-review-verifier | inherit | — | high | none |
| spec-integrator | inherit | — | high | pr-text standard/medium; threads step-up/high (contract list) |
| spec-release-manager | inherit | step-up | high | none |
| spec-researcher (new, spec-discover) | inherit | — | medium | none |
Pins to rewrite (today's values): `tools/tests/test_omp_defs.py::ModelTierTests` ×4 (tiered set becomes {spec-review-scout}; analyst no longer `@smol`; the thinking-level pin becomes "follows effort, never the tier"); `tools/tests/test_agent_defs.py` droid/opencode cases; `skills/spec-review/tests/test_review_orchestrator.py:1033` (every reader `inherit` → all but the scout); `skills/spec-discover/tests/test_flow_contracts.py:92`; spec-build `test_execute_gates.py:1175, :1186, :1333, :1396-1419`, `test_mark.py:1004, :1066`, `test_claim_registry.py:502`, `test_run_budgets.py:359`, spec-design `test_digests.py:382` (`sonnet` → `inherit`, `sonnet+1` → `inherit+1`).
Eval results that go stale (D-067, hashed `agents/` and `references/`): spec-build e7–e9 and spec-release r1–r4 → deleted in their own `chore(evals)` commit; every other skill's results are `unstamped` (no signal).

## 7. Tier file and pointers (report § 5 "three lines"; a2 Q3)
- `skills/<skill>/references/model-steps.md` ×7, byte-identical, parity-pinned (`tools/tests/test_parity.py` gains the twin rule): the grammar; the payload pair and what the session does with it per harness — Droid: `Model step: step-up` → `complexity: heavy`; otherwise effort high|medium → `medium`, low → `light`; pass `complexity` on every call; `explorer` only with an explicit tier for read-only roles; never `medium` as a GLM effort value; omp: the def aliases (`@smol` economy, `@slow` step-up, "comprehensive role, not a guaranteed one-step-up"); Claude Code: spawn-time alias + `effort` field; byte-copy/agy: inert; opencode/kilo/zcode/Codex/Gemini: not expressible in a def → the session's pick or a general-purpose agent on the stronger model; inline: a step-up role inline needs a step-up session; the fix-round rule (rounds 2–3 keep round 1's step). Three skills ship no `references/` today (spec-build, spec-ship, spec-release) — the dir is created.
- SKILL.md ×7: one harness-neutral pointer sentence naming the file (no `D-###`).
- spec-design ADR (amends D-017's mapping sentence; recreates the slot the spec-to-prod split emptied); HARNESS-FACTS :36 and :65 lose `droid-modes.md`; spec-design `decisions/INDEX.md:18` reads the real latest.

## 8. Behaviour changes (a5, with the orchestrator's rulings)
1. Wave width: `WAVE_WIDTH = 5` in `specstate.py` (master + parity), `graph.py --wave-width N` (`0` lifts), emit line states K and the message count; SKILL.md :157-158 and :90-94; `contracts/execution.md` § Wave width; not in `rules/agent-limits.md`. Tests: emit-line suffix (`test_graph.py:1818`), flag refusal, budgets green (`test_run_budgets.py:295, :327`). ADRs: spec-build (next free) + spec-design engine record.
2. Cooldown pause: `rules/engineering-rules.md:41-45` gains the cooldown (error's interval, else 1 min then 5 min; print `cooldown: <duration>`); regenerate the developer and fixer carriers (`tools/kit-rules.py`); hand-carry into confirmer and verifier briefs; SKILL.md :191-197 mirror; GLOSSARY term. ADR: spec-build (amends D-049's mirror).
3. Confirmer fan-out: `run-sequence.md` § Mode + step 5 + § Resume: batches of at most 5, one message per batch, kept order stands; no "above 20" rule; no oracle change. SKILL.md :258-260 mirror; a test pins the Mode paragraph. ADR: spec-review.
4. Carrier facts (review): fast mode runs no triage spawn and no cross-lens pass (the reserved slots are placeholders; code comment at `review_orchestrator.py:1610-1623`); a fix-review finding enters `tracked` as `fix-review-N` with `fix: pending`, labelled unconfirmed, and the next round's fixer acts on it. ADR: spec-review.
5. Light-form packaging: option (a) — spec-build ships the three lens briefs and `protocol/panel-protocol.md` as byte-identical twins; `test_parity.py` SHIPPED + twin rule; `test_sync.py` divergent-twin fixture; AGENTS.md archetype list ("execute: developer, auditor, correctness, security, quality"); `delivery-pass.md:69-79` names the shipped briefs, says the form replaces the `/spec-review branch` run and never the auditor, and names `reviewer-diff.patch` as the diff. ADR: spec-build.
6. Fix-round step rule: SKILL.md :228-229 + `contracts/execution.md` § Fix rounds bullet + GLOSSARY "model step" clause. ADR: spec-build.
7. Researcher brief: `skills/spec-discover/agents/researcher.md` (`spec-researcher`, inherit, `effort: medium`, Read/Grep/Glob/WebSearch/WebFetch, no writes/spawns); SKILL.md :96-98; `contracts/run.md:45-47`; AGENTS.md list; root persona regen; `test_flow_contracts.py` gains the generator-compatibility test; ADR: spec-discover.

## 9. Docs (a3, a1, a4)
- README :318-324 (omp derivation now an allow-list), :334-335 (Droid), :511-517 (grammar: `model`, `model-step`, `effort`).
- GLOSSARY: rows for the step labels (economy / standard / step-up), `inherit`, `@smol`, `model-step`, effort (reasoning effort) — qualified against "effort tier"; "model step" row names the marker; "cooldown pause".
- HARNESS-FACTS: :34 rewritten (allow-list, new test ids); :36 re-cited to the Droid docs + the tier file; :65 "Relied on by" → the tier file; :75 rewritten (`@slow` is omp's comprehensive role, not a guaranteed step; evidence O2/O12/O13); :85 updated (generated defs omit/rewrite); new assumption rows: agy unknown-key inertness; Kilo passes unknown keys to the provider (K2) and the kit installs to `agent/` while docs say `agents/` (K4); new fact rows (evidence = tests or the probe record): Claude ignores unknown fields (C3) and a different-model subagent needs its own `effort` (C6); omp `@slow`/thinking-level mapping pinned by test; Droid tier table accepts `custom:` IDs (probe).
- Rubric text G6/A3: `model-step: step-up` named as the second sanctioned alias; grade.py comment :70-72.
- `plans/model-effort/README.md`: index of the archive + canonical-status notes (O-1).

## 10. Droid (report § 5, memo § 5)
- Probe (nothing persistent): Step 0 find the record; probe file `/tmp/sdk-model-effort/probe-settings.json` (mediumModel = glm-5.3 id); `droid exec --settings <probe> -m <glm-5.4 id> -r low` with three `worker` calls one at a time (complexity medium / heavy / omitted), each told to reply `OK`; read the three records; plus: `explorer` with a full brief; project `settings.local.json` honoured; resumed-subagent re-resolution if cheap. Results → `plans/model-effort/droid/probe-results.md`.
- Save (only if the probe passes): backup `~/.factory/settings.json` → `settings.json.bak-<date>`; write the six `subagentModelSettings` keys (light glm-5.4 @ low, medium glm-5.4 @ high, heavy glm-5.4 @ max); read back and validate; one real kit spawn per tier used (`medium`: a spec-discover panelist payload; `heavy`: a spec-review correctness-lens payload) with the resolved model recorded; delete the probe file.

## 11. Working papers (O-1..O-4)
- Archive `/tmp/sdk-model-effort/{wave1,wave2,wave3,fix}` into `plans/model-effort/` (excluding logs, repo copies, generated trees); `plans/model-effort/README.md` (index; O-1: `wave2/final-report.md` = `plans/model-effort-matrix.md` is canonical, 24 hand edits, `assemble.py` must not be re-run over it).
- O-2: the seven census-gap rows as `added_rows` in `calibration-overrides.json`; re-run `merge.py` only (never `assemble.py`).
- O-3: accept — correctness brief balanced cell = step-up / high in `matrix.json` and the report (§ 1 row, Appendix C).
- O-4: memo `HARNESS-FACTS.md:43` → `:39`.
- Commit on the branch.

## 12. Milestones, features, routing
Routing rule for every sub-agent a worker spawns: write-capable → `worker` with explicit `complexity`; read-only → `explorer` with explicit `complexity`; never omit. Implementation and review sub-tasks are standard / high → `medium` (glm-5.4 @ high); step-up only where C-5 is met (none planned). Worker sessions themselves run on the mission runner's session model.

M0 `papers`: F0.1 archive + README (papers-worker, medium); F0.2 O-2/O-3/O-4 (papers-worker, medium); F0.3 commit.
M1 `grammar-engine`: F1.1 `tools/brief_grammar.py` + generators + grade + rubric text + tests + spec-design ADR (grammar, canonical) (code-worker, medium); F1.2 graph.py payload pair + exceptions table + `{effort}` + parity + tests + spec-design ADR (code-worker); F1.3 ledger fields + writers + retro + parity + tests + spec-design/spec-build/spec-define ADRs (code-worker); F1.4 review ask pair + table + tests + spec-review ADR (code-worker).
M2 `landing`: F2.1 brief lines + per-skill assignment ADRs + pins rewritten + personas + evals removal (kit-worker); F2.2 tier file ×7 + pointers ×7 + parity pin + spec-design ADR amending D-017 + HARNESS-FACTS :36/:65 + INDEX :18 (kit-worker); F2.3 docs: README, GLOSSARY, HARNESS-FACTS rows, rubric/grade note (kit-worker).
M3 `behaviour`: F3.1 wave width (code-worker engine part + kit-worker text part → one code-worker feature with the text edits listed); F3.2 cooldown (kit-worker); F3.3 confirmer cap (kit-worker); F3.4 review carrier facts (code-worker: contract + comment); F3.5 light-form twins + facts (kit-worker); F3.6 fix-round rule (kit-worker); F3.7 researcher brief (kit-worker).
M4 `droid`: F4.1 probe (droid-worker); F4.2 save + verify + HARNESS-FACTS rows (droid-worker).
M5 `release`: F5.1 VERSION (minor ×7) + SKILL.md `metadata.version` + CHANGELOG with `Migration:` + plugin.json (kit-worker); F5.2 README final + full gate + archive index refresh (kit-worker).

## 13. Validation gate (services.yaml) and limits
- `test`: the seven skill suites + `tools/tests/run.sh` sequentially (8 min 52 s at HEAD; spec-build 156 s, tools 148 s); `lint`: `python3 tools/drift-check.py` + docset check + `kit-rules.py --check` + `parity.py --check` + `plugin-manifest.py --check`; `typecheck`: `python3 -m compileall -q tools skills/*/scripts`; `install-check`: `bash <validate.sh> <repo>` (repo copy → generators → temp-HOME install + `--check` → drift checks), ~1 min.
- Concurrency: at most 2 validators running full gates at once; one tooling suite at a time (`test_sync.py` fans out to 12 processes). Peak RSS per suite < 46 MB.
- Pre-existing, not ours: `bash tools/sync.sh --check` on the real `$HOME` exits 1 at HEAD (8 MISSING `~/.factory/commands/spec-*.md`, never installed); the install is the user's step.
- Boundaries: never run `tools/sync.sh` in install mode from the real repo (it writes the repo too); never write under `$HOME` except F4.2's settings block; no push; no `droid` settings change outside F4.2; `grade.py` only with `--skip-sync` against the real repo.

## 14. Open items this mission does not close (recorded, not scheduled)
- Evidence gaps (Appendix B) and the 7 low-confidence census-gap units: recorded runs per tier belong to `plans/intents/model-scorecard`.
- OpenCode V1 `permission:` form (deprecated); a zcode def install; omp `@smol` resolving to a configured `default` when `smol` is unset; GLM-5.4's own effort set (inferred via `baseModelId`); whether a lower effort eases `model_rate_limited`; thinking-token volume by effort.
- Kilo install dir `agent/` vs documented `agents/` (K4): recorded as a HARNESS-FACTS assumption; not changed blind.
