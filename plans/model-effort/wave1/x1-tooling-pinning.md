# Tooling and pinning surface for model/effort assignments

Repo: /Users/lnmtan/Projects/others/SpecDevKit @ 66610a0 (main, clean). Read-only investigation; nothing under the repo or `$HOME` was written. All paths below are relative to the repo root unless absolute. Line numbers are from the files as they stand at that commit.

## 0. Verified current state (inventory)

15 briefs under `skills/*/agents/`. Frontmatter keys present on every brief: `name`, `description`, `model`, `tools`, `disallowedTools` (a nested list). No brief carries `effort:`, `thinking-level:`, `reasoning:` or any other key (grep over `skills/*/agents/*.md`: none).

| Skill | Brief file | `name:` | `model:` (file:line) | Lens / use (from `graph.py` wiring) |
|---|---|---|---|---|
| spec-define | analyst.md | spec-analyst | `sonnet` (:13) | `intent` lens — `AGENT_BRIEFS["intent"]`, `--span intent`, `--repair intent` |
| spec-design | analyst.md (byte-identical to spec-define's, md5 89ef8a92…) | spec-analyst | `sonnet` (:13) | `research` (`RESEARCH_BRIEF`), `constitution` (`REPAIR_BRIEFS`) |
| spec-design | architect.md | spec-architect | `inherit` (:12) | `tech`, `plan`, `tasks` lenses; the merged `designer` payload at Effort standard (`briefs: ["architect.md"]`) |
| spec-design | tester.md | spec-tester | `inherit` (:10) | `qa` (lensless brief) |
| spec-design + spec-build | auditor.md (byte-identical, md5 8b9dae28…) | spec-auditor | `inherit` (:12) | `approve` contract review, `tick-commit` reviewer-diff (lensless brief) |
| spec-build | developer.md | spec-developer | `sonnet` (:10) | `execute`, one payload per task (`build` lens; lensless brief) |
| spec-discover | panelist.md | spec-panelist | `inherit` (:9) | one panel wave (spec-discover D-007) |
| spec-review | spec-review-{scout,correctness,security,quality,confirmer,verifier}.md | spec-review-* | `inherit` | readers (read-only); spawned per the SKILL.md § Run sequence, not by graph.py |
| spec-review | spec-review-fixer.md | spec-review-fixer | `inherit` (:13) | the fix loop's author agent |
| spec-ship | integrator.md | spec-integrator | `inherit` (:11) | |
| spec-release | release-manager.md | spec-release-manager | `inherit` (:11) | |

Engine replicas: `graph.py` and `specstate.py` are byte-identical across spec-design / spec-define / spec-build (md5 33d3aca8… and ca27731d…), master = spec-design (confirmed by md5, matches `tools/parity.py`'s contract).

History (git, read-only): at fef1d56 (initial) `spec-surveyor` carried `model: sonnet` + `effort: low`, `spec-researcher` `model: sonnet`, `spec-task-breaker` `effort: low`. At 53010e7 (v2.4.0, D-016) task-breaker + implementer gained `model: sonnet`. At 3640b09 (the 2.0 leap, D-036) every `effort:` line disappeared (scout/builder carry `model: sonnet` only). **No ADR records the removal of `effort: low`** — D-036 records only "task-breaker's cheap tier folds into designer (inherit)". The `effort` channel (README → both parsers → omp `thinking-level: low`) still exists end to end, but nothing feeds it.

Lineage of today's two pins: analyst ← scout ← (surveyor D-012 + researcher D-012); developer ← builder ← implementer (D-016).

## 1. Frontmatter grammar and per-harness translation (as implemented)

### 1.1 What the parsers read

Both generators parse the same Claude-style block with `FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)` (`tools/omp-defs.py:71`, `tools/agent-defs.py:83`). Keys read: `name`, `description` (folded `>`/`|` supported), and — exactly — `model`, `tools`, `effort`:

- `tools/omp-defs.py:113-115`
  ```python
  key, _, val = line.partition(":")
  if key in ("model", "tools", "effort"):
      fields[key] = val.strip()
  ```
- `tools/agent-defs.py:138-140` — the identical three lines.

Dropped silently by both: **every other top-level key**, including `disallowedTools:` (all 15 briefs carry it; its nested `  - Agent` lines are indented, so they fail the `top_level` test at `omp-defs.py:101` / `agent-defs.py:126` and are never looked at). No parser knows `thinking`, `reasoning`, `maxTurns`, `permissionMode`, etc.

Other tooling touching frontmatter: `tools/plugin-manifest.py:45-49` reads only `name` + `description` from **SKILL.md** ("SKILL.md carries no tools/model/effort fields") — irrelevant to briefs. `tools/kit-rules.py` parses no frontmatter at all — it injects body sections by heading (`HEADING`/`BUDGETS_HEADING`, lines 40-42). `tools/hooks.py`: no model/effort logic (grep: only "best effort" prose at :116). `tools/grade.py`: regex over the raw text (see §5). `tools/drift-check.py`: no model/effort logic; "model" there means the node graph.

### 1.2 Per-harness table (as implemented)

| Harness | Install target | How the def is produced | Brief `model:` | Brief `effort:` | Code |
|---|---|---|---|---|---|
| Claude Code | `~/.claude/agents/<file>.md` | brief **as-is** (`cmp`-verified) | as written — `sonnet` on analyst + developer, `inherit` elsewhere | as written (none today) | `tools/sync.sh:1127-1146` (`atomic_put "$f" "$dest"` :1144), verify `:1298-1305` |
| omp | `~/.omp/agent/agents/` | `tools/omp-defs.py render()` | `inherit` or absent → **line omitted**; **any other value → `model: "@smol"`** | `low` → `thinking-level: low`; anything else → omitted | `tools/omp-defs.py:126-138` |
| opencode | `~/.config/opencode/agents/` | `render_opencode` | **dropped** (no model line) | dropped | `tools/agent-defs.py:154-160` |
| Factory Droid | `~/.factory/droids/` | `render_droid` | **forced `model: inherit`** | dropped | `tools/agent-defs.py:163-173` |
| Kilo | `~/.config/kilo/agent/` | `render_kilo` | **dropped** | dropped | `tools/agent-defs.py:176-182` |
| Antigravity (agy) | `<repo>/agents/` (committed) | **byte-verbatim copy** of the brief | as written | as written | `tools/agent-defs.py:246` |
| zcode | none | — (fallback spawn: frontmatter-stripped body) | not carried | not carried | `tools/sync.sh:54`, HARNESS-FACTS:73 |
| Codex, Gemini CLI | none | — | not carried | not carried | HARNESS-FACTS:71-72 |

### 1.3 Code quotes

omp (`tools/omp-defs.py:126-138`):
```python
def render(name: str, desc: str, fields: dict, body: str) -> str:
    fm = [f"name: {name}", "description: '" + desc.replace("'", "''") + "'"]
    model = fields.get("model")
    if model and model != "inherit":
        fm.append('model: "@smol"')
    tools = fields.get("tools")
    if tools:
        mapped = omp_tools(tools)
        if mapped:
            fm.append(f"tools: {mapped}")
    if fields.get("effort") == "low":
        fm.append("thinking-level: low")
    return "---\n" + "\n".join(fm) + "\n---\n" + body
```
Docstring contract (`tools/omp-defs.py:27-37`): "`model: inherit` (or absent) => omitted … Any other explicit model name (e.g. `model: sonnet`) is the source brief's own signal that this role is a deliberate cost-downgrade from the flagship default — ported to omp's built-in `@smol` role alias … Tiering is data-driven: any brief whose `model:` isn't `inherit` gets the mapping" and "`effort: low` -> `thinking-level: low`; absent -> omitted."

Droid (`tools/agent-defs.py:163-173`):
```python
def render_droid(name, desc, fields, body):
    if not DROID_NAME.match(name):
        sys.exit(f"{name}: invalid droid name (^[a-z0-9-_]+$)")
    ids = list(dict.fromkeys(
        DROID_TOOLS[n] for n in claude_names(fields.get("tools", ""))
        if n in DROID_TOOLS))
    fm = [f"name: {name}", f"description: {q(desc)}", "model: inherit"]
    if ids:
        fm.append("tools: read-only" if set(ids) <= DROID_READONLY else
                  "tools: [" + ", ".join(f'"{i}"' for i in ids) + "]")
    return "---\n" + "\n".join(fm) + "\n---\n" + body
```
Docstring (`tools/agent-defs.py:26-29`): "description, model: inherit ALWAYS — pinning Factory model IDs guessed from Claude family names would risk a DroidValidator load error on every wrong guess; model steps belong on the Task call (complexity), not the def."

opencode (`:154-160`) and kilo (`:176-182`) build `description`, `mode: subagent`, a `permission:` map from `tools:` and `  task: deny` — `fields["model"]` and `fields["effort"]` are never referenced.

### 1.4 Value semantics and silent drops (the decision-relevant part)

1. **omp collapses every explicit model to one bucket.** The test is `model and model != "inherit"` (case-sensitive). `sonnet`, `opus`, `haiku`, `glm-4.6`, `Sonnet`, `"sonnet"` (quoted) all render `model: "@smol"`. A brief written `model: opus` to mean *one step up* renders as a step **down** on omp, with no warning.
2. **omp honours only `effort: low`.** `medium`, `high`, `max`, `xhigh`, `Low` are parsed into `fields["effort"]` and never rendered — a no-op line that reads like a decision.
3. **opencode / droid / kilo drop both keys.** Droid rewrites `model:` to `inherit` unconditionally.
4. **`disallowedTools` is dropped** by every generated dialect (the "no spawn" rule is re-derived from `tools:` instead: `task: deny` on opencode/kilo, `DROID_TOOLS` on droid).
5. **The kit's only "model id" surface is Claude Code (as-is) and agy (byte copy).** Everywhere else the brief's `model:` value is either erased or replaced by `@smol`.
6. UNVERIFIED (nothing in-repo): whether Claude Code honours an `effort:` key in agent frontmatter, and which `thinking-level` values omp accepts beyond `low` (the kit only ever emits `low`; `models.md` is omp's doc, not in this repo). HARNESS-FACTS has no row for either.

## 2. Tests that pin model/effort/thinking

Staging note: `tools/tests/test_omp_defs.py::staged_archetypes` (:24-33) copies the agents of **spec-define, spec-design, spec-build only** into one dir; `tools/tests/test_agent_defs.py::staged_archetypes` (:42-56) adds spec-review's six reader briefs. Nothing in tools/tests stages panelist, integrator, release-manager or the fixer for model assertions. "Breaks when" columns: (a) a brief's `model:` changes, (b) an `effort:` line is added, (c) omp-defs learns `effort: medium|high` → `thinking-level`.

### 2.1 Tooling suite (`tools/tests/`)

| file::Class::test | Asserts | Breaks when |
|---|---|---|
| `test_omp_defs.py::ModelTierTests::test_tiered_set_matches_decisions_012_and_016` (:97) | `{n for n,f in _ROLE_FIELDS if f.get("model") and f["model"] != "inherit"} == {"spec-analyst", "spec-developer"}` over the staged trio briefs | (a) architect/tester/auditor → non-inherit; analyst or developer → `inherit`; a new trio brief with an explicit model. **Does not see** spec-review/discover/ship/release briefs |
| `test_omp_defs.py::ModelTierTests::test_model_alias_is_quoted` (:104) | analyst render contains exactly `model: "@smol"` | (a) analyst → `inherit`; any change to the quoting |
| `test_omp_defs.py::ModelTierTests::test_non_tiered_roles_have_no_model_line` (:112) | auditor, architect, tester renders have no `model:` line | (a) any of those three → non-inherit |
| `test_omp_defs.py::ModelTierTests::test_thinking_level_unaffected_by_model_tier` (:117) | developer render has a `model:` line; **none** of analyst/developer/architect/tester/auditor renders has `thinking-level:` (comment :122 "no archetype carries `effort:`") | (b) `effort: low` on any of the 5 trio archetypes. Today does **not** break on `effort: medium|high` (dropped). After (c) it breaks the moment a trio brief carries any `effort:` — the test itself encodes "no archetype carries effort" and must be rewritten to the new decision |
| `test_omp_defs.py::GenerationEndToEndTests::test_second_skill_needs_no_new_code` (:313) | synthetic brief `model: inherit` → `assertNotIn("model:", rendered)` | only if the `inherit` → omitted rule changes |
| `test_omp_defs.py` fixtures (`scratch_skill` :66-75, `WriteGateTests::test_owned_update_is_applied_and_remanifested` :271-279, `GenerationEndToEndTests::test_second_skill_needs_no_new_code` :322) | use `model: inherit` as fixture text; no model assertion | — |
| `test_agent_defs.py::DroidDefsTests::test_names_valid_and_model_inherits` (:192) | every `spec-*.md` droid def `assertIn("model: inherit", fm)` | only if `render_droid` changes — i.e. (c) if a per-role `complexity`/model were emitted on the def (D-015/D-017 forbid the model half) |
| `test_agent_defs.py::KiloDefsTests::test_model_omitted_and_body_verbatim` (:239) | `assertNotIn("model:", fm)` for every staged kilo def; body verbatim | only if `render_kilo` gains a model line |
| `test_agent_defs.py::AgyDefsTests::test_personas_are_byte_verbatim_copies` | bytes equal to the brief | only if the agy target changes (it is a copy, so it carries whatever the brief says) |
| `test_agent_defs.py::OpencodeDefsTests` (all) | **no assertion on `model:` at all** | never — a `render_opencode` that starts emitting a model line passes the suite (gap) |
| `test_grade.py::HelperTests::test_hardcoded_model_detection` (:54) | `HARDCODED_MODEL` hits `opus`, misses `sonnet` and `inherit` | only if the regex changes (e.g. a new alias is exempted/penalised) |
| `test_parity.py::ArchetypeParityTests::test_shared_briefs_identical_across_the_trio` (:58) | `agents/analyst.md` (define + design) and `agents/auditor.md` (design + build) have one sha256 | (a)/(b) applied to one copy only |
| `test_parity.py::ArchetypeParityTests::test_each_skill_ships_only_its_span_archetypes` (:50) | exact file set per trio skill | adding a brief to a trio skill |
| `test_kit_rules.py::BudgetsTruthTests::test_developers_fix_cap_matches_the_engine` (:118) | developer.md § Budgets states `Fix rounds: at most {FIX_CAP-1} per task` and ``(fix 5/5) — the stop marker`` | only if the budget bullet (which also says "Rounds 1–3 run on your brief's model; round 4 goes to a fresh developer one model step up") is reworded past those two phrases |
| `test_manifests.py::PluginAgentScanTests::test_every_agents_file_is_a_role` (:99) | every `agents/*.md` has `^name: \S` and `^description:` | never for model/effort |
| `test_sync.py::SyncShTests::test_sync_never_touches_a_harness_settings_file` (:939) | `~/.claude/settings.json` `{"model": "sonnet"}` untouched | unrelated to briefs (false positive on grep) |
| `test_drift_check.py::...::test_model_drift_fails_and_restoration_repairs` (:156) | diagram **node-model** drift | unrelated (false positive) |

### 2.2 Skill suites (`skills/*/tests/`)

| file::Class::test | Asserts | Breaks when |
|---|---|---|
| `spec-discover/tests/test_flow_contracts.py::PanelContractTests::test_panelist_brief_is_def_generator_compatible` (:87) | `"model: inherit" in fm` for panelist.md | (a) panelist's model changes. Not (b) |
| `spec-review/tests/test_review_orchestrator.py::JudgeBriefTests::test_reader_briefs_grant_files_only` (:1025) | each of the six reader briefs matches `^model: inherit$` and `^tools: Read, Grep, Glob$`; the fixer only `^tools: …$` | (a) any reader's model changes. **The fixer's `model:` is unpinned.** Not (b) |
| `spec-design/tests/test_graph.py::Exec006RunnerTemplateTests::test_each_placeholder_gets_a_real_value` (:1782) | tech and qa `--runner` lines end with `--model inherit` | (a) architect.md or tester.md → non-inherit |
| `spec-design/tests/test_graph.py::RunLedgerTests::test_emit_writes_one_wave_row_per_payload_with_the_requests_facts` (:3059) | `wave` rows for `tech` and `qa` carry `"model": "inherit"` | (a) architect.md / tester.md |
| `spec-design/tests/test_graph.py::RunLedgerTests::test_the_sweep_joins_a_digest_to_the_wave_row_of_its_payload` (:3106) | `digest` row and provenance line `model inherit` for `tech` | (a) architect.md |
| `spec-design/tests/test_graph.py::RunLedgerTests::test_the_sweep_refuses_a_digest_whose_report_lacks_a_required_tool` (:3159) | `capability_missing` row `"model": "inherit"` for `tech` | (a) architect.md |
| `spec-design/tests/test_graph.py::Graph020PipelineShorteningTests::test_state_json_carries_effort_with_large_default` (:2631) | `--state-json` `effort` = the **doc-level** `**Effort**` tier (standard/large; `tiny` → standard) | never — this is the "effort tier" ladder, not an agent effort |
| `spec-design/tests/test_digests.py::LineGrammarTests::test_a_provenance_line_is_ignored_by_every_line_grammar` (:377) | a hardcoded provenance line containing `model sonnet` is ignored by every digest grammar | never (fixture literal) |
| `spec-build/tests/test_execute_gates.py::Gate011RunLedgerTests::test_emit_writes_one_wave_row_per_payload_with_the_requests_facts` (:1315) | execute `wave` row `"model": "sonnet"` | (a) developer.md |
| `spec-build/tests/test_execute_gates.py::Gate011RunLedgerTests::test_a_headless_run_leaves_the_whole_story_in_the_ledger` (:1365) | claim and digest rows `model == "sonnet"`; provenance line `model sonnet`; retro table `… \| implementer \| build \| sonnet ` | (a) developer.md |
| `spec-build/tests/test_execute_gates.py::Gate009HeadlessExecuteTests::test_the_round_that_steps_the_model_needs_a_runner_naming_it` (:1144) | `{model}` → `sonnet+1` on fix round 4; `["sonnet", "sonnet"]` on other payloads; refusal line when the template lacks `{model}` | (a) developer.md (the `+1` suffix is applied regardless of the base value) |
| `spec-build/tests/test_mark.py::RunLedgerTests::test_claim_appends_one_row_per_task_with_the_requests_facts` (:1053) | claim row `"model": "sonnet"` **and the exact key order** `[…, "payload", "model", "harness", "prev"]` | (a) developer.md; and any new ledger field (e.g. `effort`) — the key-order list is exhaustive |
| `spec-build/tests/test_mark.py::RunLedgerTests::test_the_line_is_built_from_the_wave_row_that_recorded_the_payload` (:1168) | digest row/provenance line built from a `REQUEST` fixture (`model="sonnet"`, :1004) | never (fixture-built; the real claim row's model is not asserted here) |
| `spec-build/tests/test_mark.py::RunLedgerTests::test_a_forged_provenance_line_is_treated_as_malformed` (:1292) | a forged line with `model="opus"` is refused | never |
| `spec-build/tests/test_mark.py::TransitionTableTests::test_table_fail_announces_round_guidance` (:330) | `mark.py fail` prints `spawn one model step up` at round 4 | only if mark.py's text changes |
| `spec-build/tests/test_execute_gates.py::Gate006WaveAndFixRoundTests::test_an_open_fix_round_reopens_a_landed_task_with_its_evidence` (:782) and `::test_native_agents_payload_names_the_type_and_omits_the_brief` (:899) | the `Model:` header line on round 4 only; native payload keeps the brief only on that round | never for a brief's frontmatter value |
| `spec-build/tests/test_run_budgets.py` (:359), `test_claim_registry.py` (:502) | `graph.WrittenPayload(…, "sonnet")` literals | never |

Summary: a developer `model:` change breaks 5 spec-build tests + 1 tools test (the tiered set); an analyst change breaks 2 tools tests (+ parity if one copy); an architect/tester change breaks 2 tools tests + 4 spec-design tests; a reader/panelist change breaks 1 skill test each. An `effort: low` line on a trio archetype breaks exactly one test (`test_thinking_level_unaffected_by_model_tier`); `effort: medium|high` breaks nothing and changes nothing.

## 3. Decisions governing model/effort

| ADR | Decision (1–3 lines) | What a change must respect |
|---|---|---|
| `skills/spec-design/decisions/012-omp-model-tiering.md` | Port the Claude-side tiering (`surveyor`, `researcher` → `sonnet`) into omp as `model: "@smol"`; every other role stays inherit. Records that task-breaker had `effort: low` → `thinking-level: low` "but not model". Names `spec-implementer` and `spec-reviewer` as roles that "should not run cheaper without the same kind of explicit, reviewed decision this ADR is making". | `@smol` is "the *named, harness-owned* role, not a hardcoded model id". Reviewer lock. History — not to be rewritten (D-070 d3). |
| `…/016-round-one-cheap-tier.md` | **The developer's pin.** task-breaker + implementer `inherit` → `sonnet` ("the volume roles": one implementer per task × up to five rounds). Safety argument: outputs sit behind mechanical gates (`check.py`, proofs) and "the fix-round loop (≤5/task) already assumes a capability tier *up* — rounds 1–3 re-brief the same agent, rounds 4–5 go to a fresh implementer one tier up". "A user who wants the old behavior restores it with two frontmatter lines and a sync." | Cost-if-wrong named: "@smol implementers producing more fix rounds than they save", bounded by the ladder and visible per task. The ladder rung it relied on was later found not to exist in the engine (D-068/D-087). Assumptions it leans on: tasks are "commit-sized by construction"; a wrong implementation is caught mechanically before it lands. |
| `…/017-droid-spec-mission-modes.md` | Droid adaptation is a separate surface; "Task `complexity` mirrors the briefs' `model:` frontmatter (the D-016 cheap tier maps to `light`), keeping the tiering signal single-sourced." | The mapping file `references/droid-modes.md` **does not exist in the tree** (deleted in 1949401; D-017 and HARNESS-FACTS:36/:65 still point at it). The one surviving statement of the mapping is the sentence above. |
| `…/033-kilo-harness-support.md` | Kilo defs: "model omitted — Kilo wants provider-prefixed IDs the briefs don't carry". | Same pattern as opencode. |
| `…/068-round-4-payload-carries-the-model-step.md` | An implementer payload whose open round is 4 carries `- Model: this round runs one model step above the developer brief's model …`; under `--native-agents` that payload keeps the brief. d4: "**No model id, no frontier change.** The step is stated relative to the brief's `model:` … naming a model is the orchestrator's move". | No model id anywhere in the kit; the step is relative. Cost if wrong: "nothing mechanical verifies which model answered". |
| `…/070-tier-is-the-contract-tier-alone.md` | d1 `tier` = contract tier only; the `**Effort**` header's value is the "effort tier", always qualified. d2 "A model's strength is a `model step`". d3 "History keeps the old words: decision records … are not rewritten." | Vocabulary in every new ADR/doc/message: `contract tier`, `effort tier`, `model step`. |
| `…/087-the-model-step-is-honored-or-refused-by-a-headless-run.md` | `{model}` is a runner placeholder: the brief's `model:` (`inherit` when none), `<model>+1` on the model-step round; a template without `{model}` stops the wave `model_step_refused` before anything is claimed. "The kit still names no model id; each harness resolves the step its own way". | `{model}` "describes the request, like the ledger's `model` field, and nothing verifies which model answered". |
| `…/075-run-ledger-and-provenance-lines.md` | d1 enumerates the ledger fields (run, wave, task, node, role, lens, stem, payload, input, model, harness, digest, outcome). d2 "`model` is the brief's frontmatter `model:` value, `inherit` when it names none". Cost: "`model` and `harness` describe the request, not the model a harness resolved". | The field set is closed — `ledger_row` raises on anything else. A new field (e.g. `effort`) is an amendment to D-075 (spec-design) **and** D-055 (spec-build). |
| `…/036-five-archetypes-lens-payloads.md` | Eight roles → five archetypes, lens = payload data. "Tier note: task-breaker's cheap tier folds into designer (inherit) — the price of one-archetype-per-doc; scout and builder keep the cheap tier, reviewer stays inherit (D-012/D-016)." | A per-**lens** model (e.g. cheap `tasks`, flagship `tech`/`plan`) is inexpressible in frontmatter — one brief per archetype. Only a payload line or the runner could carry it. |
| `…/024-mechanical-effort-tier.md` | `**Effort**: tiny|standard|large` on spec.md collapses the design wave at `standard` into one merged designer payload (qa separate). | This is the doc-level "effort tier" (which spawns happen), not an agent thinking depth. D-070 requires the qualifier. |
| `…/015-harness-support-model.md` | "Droid defs never pin models: a wrongly guessed Factory model ID is a load error, and cost tiers already ride the Task call's `complexity` argument." | A per-role Droid `complexity` cannot be a def-level `model:`; it belongs on the Task call, which the kit never issues (the orchestrator session does). |
| `…/035-one-engine-no-dialects.md` | Retired the per-harness workflow dialects; "per-run tiering still exists wherever the chosen runner supports it — it is a property of the runner command, not a kit surface". | Tiering beyond the brief's `model:` is the runner's business. |
| `…/007-merged-agent-files.md` | One file per agent: frontmatter + brief; "the fallback spawn strips the frontmatter and uses the body as the system prompt". | Fallback harnesses (zcode/Codex/Gemini) never see `model:`/`effort:` — only the body. |
| `skills/spec-build/decisions/051-…` | Four fix rounds spawn, the fifth failure stops; round 4's payload carries the model step; "**No stronger model is a said thing**" — where the harness offers none, say so in run output; `Mode: fast` has no spawn to step up. | Orchestrator must state a missing stronger model rather than silently re-run. |
| `…/052-model-step-replaces-the-model-tier.md` | "`tier` means the contract tier only … A model's strength is a `model step` … a model stronger than the one the brief's `model:` line pins … The kit names no model id". Same vocabulary rule as D-070, spec-build side. | as D-070 |
| `…/055-run-ledger-and-provenance-lines.md` | spec-build adoption of D-075: claim row records "the developer brief's frontmatter `model:` value, and the harness"; "a round-4 payload's one model step up is visible only in the `fail` rows that precede it". | Ledger never records the step; closed field set. |
| `…/060-skill-keeps-the-happy-path.md` | d3 "**No decision numbers in instructions.** An instruction sentence loses an inline `D-###` citation". | A new model/effort decision's SKILL.md text must not carry `D-###` (contracts and ADRs keep them). |
| `…/066-…` | Fix-round payload states the rounds' arithmetic and, from round 2, the same-signature rule; round-4 `Model:` line says it is the last that spawns. | Payload text pinned by tests (`model_line` in `Gate006WaveAndFixRoundTests`). |
| `…/068-…` | `land --resolution-from-digest` closes a headless fix round. | No model content. |
| `…/069-…` | Budget is a ceiling; a wave past it is refused whole. | No model content (D-089 in spec-design notes the model step is untouched). |
| `…/044-same-failure-signature.md` | Same failing command across rounds suspects the plan, "not a capability event"; "The tier-up round (round 4) is spared for failures that actually vary, which is the only kind a stronger model can hold." | Bounds when the model step is worth spending. |
| `…/043-typed-deviations.md` (:31) | "no fix round, no higher tier; a stronger model re-implements a …" | typed deviations never trigger the step. |

No ADR in any skill governs an **agent-level `effort:`** key today: the only ADR text mentioning it is D-012's historical note about task-breaker's `effort: low`, and that line was removed from every brief without a record (see §0).

### 3.1 ADR procedure (C-05) and next free numbers

Rule text — `AGENTS.md:65-67`: "**Decisions are append-only ADRs** in each skill's `decisions/` (D-###); every divergence from a doc contract gets its own entry rather than a silent edit (C-05)." `GLOSSARY.md:139`: "| ADR (D-###) | an append-only decision record; every divergence from a doc contract gets its own entry (C-05) | `skills/<name>/decisions/` |". `skills/spec-design/decisions/INDEX.md:3-4`: "ADRs are append-only. The split reused four numbers, so a bare `D-002`, `D-003`, `D-005`, or `D-006` is ambiguous — cite the file. `D-077` was never recorded — a gap in the numbering, not a missing file." and `:18`: "New decisions continue from the highest number". The `C-05` label's own definition list is **not in the tree** (grep: only the two references above) — UNVERIFIED where it lives.

Formats in use: prose `# D-0NN: title` + `**Decision**` + `**Cost if wrong**` (D-012, 016, 068, 070, 087, spec-build 051–069) and bullet `- **Context** / - **Decision** / - **Consequences**` (D-033, 036, 035). Spec-design `INDEX.md` only indexes the eight ambiguous pre-split numbers plus the "latest" sentence.

Next free D-### per skill (highest file + 1):

| Skill | Highest file | Next free |
|---|---|---|
| spec-design | 096 | **D-097** — note `INDEX.md:18` already says "(D-097 is the latest)" although no 097 file exists; a new D-097 makes that line true only if its sentence is bumped |
| spec-build | 074 | D-075 |
| spec-define | 026 | D-027 |
| spec-discover | 013 | D-014 |
| spec-review | 031 | D-032 |
| spec-ship | 010 | D-011 |
| spec-release | 008 | D-009 |

Versioning: each skill versions independently (`skills/<name>/VERSION`, all 0.2.0 except spec-build 0.3.0); `RELEASE.md:26-28` "patch for behavior fixes, minor for features"; spec-release D-005 "feature → minor … the highest level wins".

## 4. Engine use of the brief's model

**`graph.py`** (master `skills/spec-design/scripts/graph.py`; byte-identical replicas in spec-define and spec-build):

- `brief_model(item)` (:1560-1564) — the one reader:
  ```python
  def brief_model(item: dict) -> str | None:
      """The `model:` the payload's brief frontmatter names — `inherit`
      when it names none; None when no brief can be read."""
      brief = item.get("brief") or (item.get("briefs") or [None])[0]
      return specstate.brief_model(SKILL_DIR / "agents" / brief) if brief \
          else None
  ```
  For the merged designer item (`"brief": None, "briefs": ["architect.md"]`, :1499-1503) it reads the first brief — architect.md.
- `model_step(item)` (:1568-1573): `item["node"] == "execute" and entry.fix_round == MODEL_STEP_ROUND` with `MODEL_STEP_ROUND = 4` (:306). **Only the developer's payload on round 4 ever steps.**
- `payload_model(item)` (:1582-1586): `model = brief_model(item) or specstate.INHERIT_MODEL; return model + MODEL_STEP_SUFFIX if model_step(item) else model` with `MODEL_STEP_SUFFIX = "+1"` (:1579).
- `MODEL_STEP_LINE` (:307-311): `- Model: this round runs one model step above the developer brief's model — fix round 4, the last round that spawns, after rounds 1–3 came back wrong at that model: four rounds spawn, the fifth failure stops` — appended to the header only when `step_up` (:1744-1745). `NATIVE_MODEL_STEP_NOTE` (:316-323) gives the two routes (spawn-time override on the registered type, else a general-purpose agent on the stronger model).
- `wave` ledger row (:1964-1970): `ledger_row(SKILL_NAME, "wave", …, input=fingerprint, model=brief_model(item), harness=harness)` — records the brief's line, never the `+1`. Emit line (:1971-1977) prints `— fix round 4: runs one model step above the developer brief's model`.
- `--runner` template: `substitute()` (:2009-2017) replaces `{prompt_file} {role} {spec_dir} {skill_dir} {model}`; `{model}` takes `payload.model` (:2333, :2586). **There is no `{effort}` placeholder.** Refusal (:2523-2546): a wave holding a round-4 implementer payload under a custom runner whose template lacks `{model}` stops `AWAITING ORCHESTRATOR: execute: the --runner template names no {model} — …` and returns `0, "model_step_refused", "execute"` — nothing claimed. The print runner and `--dry-run` are exempt.
- `--native-agents` (:1726-1737): payload names the type and omits the brief, **except** on the step-up round, which keeps the brief under `NATIVE_MODEL_STEP_NOTE`. CLI help `:3333-3341` (`--native-agents`), `:3351-3359` (`--runner`).
- `--launch-check` (:2128-2195): pure doc-state weight (`gate`/`complete`/`held`/`single`/`wave`); **no model or effort logic**.
- `AGENT_BRIEFS` (:433-442), `RESEARCH_BRIEF` (:455), `REPAIR_BRIEFS` (:462-467): node → (role, brief, lens) — the only table deciding which brief (hence which `model:`) a spawn gets. `LENSLESS_BRIEFS = frozenset({"tester.md", "developer.md", "auditor.md"})` (:476).
- Doc effort: `effort = specstate.spec_effort(spec_text)` (:2702) → `"effort": effort` in `--state-json` (:3177); `merge_design` at `state.get("effort") == "standard"` (:1467-1471). This is the **effort tier** (which spawns happen), unrelated to any agent `effort:` key.

**`specstate.py`** (master, replicated):
- `brief_model(brief)` (:707-716): `re.search(r"^model:[ \t]*(\S+)", front.group(0), re.M)` → the first token, else `INHERIT_MODEL = "inherit"` (:654). A quoted value keeps its quotes (`model: "sonnet"` → `"sonnet"`).
- `LEDGER_FIELDS` (:650-652): `("run", "wave", "task", "node", "role", "lens", "stem", "payload", "input", "model", "harness", "digest", "outcome", "tools-reported")` — **no `effort`**. `PROVENANCE_FIELDS` (:657-658): `("run", "role", "lens", "model", "harness", "payload", "input", "recorded")`.
- `ledger_row()` (:796-807): `unknown = set(fields) - set(LEDGER_FIELDS); if unknown: raise KeyError(f"not run-ledger fields: …")`. So `effort` cannot ride a ledger row without editing `LEDGER_FIELDS` — and D-075 d1 / D-055 d1 enumerate the fields, so that edit **is an amendment to D-075 and D-055** (the model-scorecard intent says the same: "The field set is closed … a new event or field is an amendment to D-075"). `provenance_line()` (:1000-1015) renders from `PROVENANCE_FIELDS` order; `_provenance_verifies` parses by key, so a new field also changes every existing provenance line's grammar (old lines would still verify only if the parser tolerates a missing key — UNVERIFIED, not traced).
- `spec_effort()` (:319-327): `EFFORT_TIERS = ("standard", "large")`, `EFFORT_ALIASES = {"tiny": "standard"}` (:77-78); unknown → `large`.

**`review_orchestrator.py`** (spec-review): reads the briefs' frontmatter **only for `tools:`** — `_brief_tools()` (:828-840) takes the one `tools:` line for the capability handshake — and `brief_body()` (:1850-1860) strips the frontmatter and uses the body as the confirm/verify system prompts (`BRIEF_SYSTEMS`, :1847). It never reads `model:` or `effort:`. Grep for `model|effort|thinking|complexity` in the file: only "complexity" as a review smell. So for spec-review the brief's `model:` reaches only Claude Code (as-is) and agy (copy); omp would render any explicit value as `@smol`; droid/opencode/kilo get nothing.

**`mark.py`** (spec-build): `DEVELOPER_BRIEF` (:209); the claim row (:488-497) records `model=specstate.brief_model(DEVELOPER_BRIEF), harness=harness` — the brief's line even for a round-4 claim. `fail` prints `round 4: spawn one model step up` at `n == 4` (:1068-1069) and "another round, or a stronger model" on a same-signature run (:1063-1067). No effort logic.

**Other skills' engines**: spec-discover, spec-ship, spec-release ship no `graph.py`; their spawns are SKILL.md prose + the brief. spec-discover/spec-ship/spec-release/spec-define SKILL.md files contain no `model`/`effort` instruction (grep; spec-define SKILL.md:63-70 only says "prints the line `… — agent type spec-analyst`").

## 5. Rules carriers, grading (G6), glossary terms

**Rules carriers — mechanics confirmed.** Sources: `rules/engineering-rules.md` (no model text) and `rules/agent-limits.md` (the developer's bullet, `## spec-build developer` :16, :18-27: "**Fix rounds: at most 4 per task.** … Rounds 1–3 run on your brief's model; round 4 goes to a fresh developer one model step up (its payload's `Model:` line says so). Four rounds spawn, the fifth failure stops …"). `tools/kit-rules.py` `HEADING`/`BUDGETS_HEADING` (:39-40), `CARRIERS` (:41-46) = `skills/spec-build/agents/developer.md` ("spec-build developer") and `skills/spec-review/agents/spec-review-fixer.md` ("spec-review fixer"); `inject()` replaces the span from `## Engineering rules (kit-wide)` to the next `## ` heading and from `## Budgets (kit-enforced)`; frontmatter is untouched. Regenerate: `python3 tools/kit-rules.py`; verify: `python3 tools/kit-rules.py --check` (the `kit-rules` drift-check category, `tools/drift-check.py:229-232`); `tools/sync.sh:1041-1043` refreshes both carriers before every install and `:1388` runs `--check`. Pinned by `tools/tests/test_kit_rules.py` (carriers match sources; fix-cap text derived from `graph.FIX_CAP`; only developer + fixer carry the rules). `rules/agent-limits.md` is the one place a per-role **model sentence** for the developer already lives in a generated carrier — an effort sentence for the developer/fixer would naturally land there.

**Grading.** `rubrics/skills-and-agents-review-rubric.md:134-137` G6 (10, mechanical): "10 − 3 per hardcoded provider-specific model name in frontmatter (`opus`, `haiku`, `gpt-*`, `glm-*`, `gemini-*`, `claude-*`); `sonnet` is exempt — the family-level tier alias the install pipeline translates (omp-defs → `@smol`, D-012)." `rubrics/kit-grading-rubric.md:122-125` A3 (10 mechanical + 5 judgment "tier assignment fits the role's judgment load"): same rule, "floor 0". Grader: `tools/grade.py` exists — `HARDCODED_MODEL` (:73-77):
```python
HARDCODED_MODEL = re.compile(
    r"^model:\s*(opus|haiku|gpt-[\w.-]*|glm-[\w.-]*|"
    r"gemini-[\w.-]*|claude-[\w.-]*)\s*$",
    re.IGNORECASE | re.MULTILINE,
)
```
applied per brief at :371 (`model_hits = HARDCODED_MODEL.findall(text)`) and scored at :383 `"A3": {"earned": max(0, 10 - 3 * len(model_hits)), "max": 10}`. Comment :70-72: "`sonnet` is the sanctioned family-level tier alias the install pipeline translates (omp-defs.py -> @smol, D-012); only provider-specific names are portability defects." Consequences: the grader penalises `opus` and `haiku` exactly like provider ids, so a "step up" cannot be written `model: opus` without losing 3 points; and it does **not** catch ids outside its list (`o3`, `kimi-k2`, `glm4` without hyphen…) nor does it look at `effort:` at all. `tools/tests/test_grade.py` pins the three-way behaviour (hit `opus`, miss `sonnet`, miss `inherit`) and that the dimension tables mirror the rubric.

**Glossary** (`GLOSSARY.md`):
- :45 `| contract tier | \`**Tier**: tiny \| full\` on spec.md — one-file contract vs the five-file docset (D-037); absent reads full. \`tier\` alone always means this: the \`**Effort**\` header's value is the *effort tier*, and a model's strength is a model step | …`
- :46 `| model step | a model's strength relative to the brief's \`model:\` line — "one model step up" names the round-4 escalation a fix-round payload's \`Model:\` line carries; the same step reaches a headless runner through \`{model}\`, the \`--runner\` template's placeholder — the brief's model on every other payload, \`<model>+1\` on that round: a step relative to the brief's own model, never a model id, for the runner to resolve. Not a tier: \`tier\` is the contract tier | …`
- :23 `run ledger` row: "every row records the request (role, lens, payload sha, docset fingerprint, the brief's \`model:\` — that line itself, never the \`<model>+1\` … the \`--harness\` name), never an agent's claim".
- There is **no standalone `effort tier` row** and **no row for an agent-level effort/thinking depth**; "effort tier" exists only inside the `contract tier` row and means the doc-sizing ladder.

## 6. Sizing (`**Effort**` tier) and Droid modes → complexity mapping

`skills/spec-design/references/sizing.md` (header `## Choosing tier and effort`; there is no literal `**Effort**` heading — the `**Effort**` is the spec.md header it documents):
- "**`Effort: standard`** (the template default) — one merged architect payload authors tech then plan, with the tester separate in the same wave; tasks follows as its own spawn once test.md exists. Use for work inside one area."
- "**`Effort: large`** — tech and qa as their own spawns, then plan, then tasks. Use for work spanning services or areas, or research-heavy work. … When unsure start at standard — Effort can be raised at any repair run. A missing or unknown Effort reads large."
- "**`Mode: fast`** (tiny only) — the session implements the tasks itself: execute still emits each task's payload and `mark.py claim` … but no developer is spawned …"
- "Effort has exactly these two values. `tiny` is a Tier, never an effort; a doc still carrying `Effort: tiny` reads standard. The intent's `**Effort**` line is the intake's guess; spec.md's header is the one the engine reads."

So at `standard` the spawns are: analyst (research, on demand) → merged **designer = architect.md once** (tech + plan lenses) ∥ **tester** → **architect** (tasks lens) → **developer** per task → **auditor** (tick-commit diff). At `large`: architect(tech) ∥ tester → architect(plan) → architect(tasks). Both effort tiers spawn the same briefs; only the wave shape changes. `spec-design/SKILL.md:165-169` (§ Choosing tier and effort) points at this file.

Droid modes: `skills/spec-design/references/droid-modes.md` **does not exist** (nor `mission-brief.md`); `references/` holds only `constitution.md` and `sizing.md`. Git: the file was deleted in 1949401 (the three-skill split) and nothing replaced it; HARNESS-FACTS:36 ("The Droid adaptation lives in `references/droid-modes.md`") and :65 still cite it. The only surviving mapping text is D-017: "spec mode = spec/clarify/research-gate on paper, ExitSpecMode approval ≠ `Status: approved`; mission mode = orchestrator-session-only execution, workers excluded …; **Task `complexity` as the model tier**" and "Task `complexity` mirrors the briefs' `model:` frontmatter (the D-016 cheap tier maps to `light`)". README:334-335: "`model: inherit` always — model steps ride the Task `complexity` argument, not the def". Nothing in the kit emits a `complexity` value; the valid value set (`light` and what else) is UNVERIFIED in-repo.

## 7. HARNESS-FACTS rows touching models/effort

| Line | Section | Row (abridged) | Implication for a per-role model/effort decision |
|---|---|---|---|
| 34 | Fact | "omp defs are derived, not invented: `model: inherit` or absent → no model line …; any explicit model in a brief's frontmatter → `model: "@smol"` … quoted because `@` is a reserved YAML indicator." Consequence: "The model step is decided once in the briefs (D-012/D-016) and ports itself on the next sync; there is no second, omp-side answer to drift." | A brief's explicit model has exactly one omp meaning: cheap tier. Any richer ladder (medium, step-up alias) needs a new omp mapping and a new fact row. |
| 36 | Fact | "… droid defs never pin models (a wrongly guessed Factory model ID is a load error) … model steps ride the Task call's `complexity` argument instead of a def-level model." (cites the missing `droid-modes.md`) | Droid cannot receive a model from a def; a per-role `complexity` must be carried somewhere the orchestrator reads (payload/contract), or the decision stays implicit. |
| 42 | Fact | "… `--native-agents` … names the type and omits the brief — except a round-4 fix payload, which keeps it for a harness whose spawn cannot override the registered type's model" | The payload is an accepted carrier for a model instruction (the `Model:` line precedent). |
| 52 | Fact | Provenance: "every `--emit-spawns` payload writes a `wave` row … the brief's frontmatter `model:`, the `--harness` string … The rows describe the request … not the model a harness resolved" | An effort decision is invisible to the ledger/provenance/retro today; evidence per role×model (model-scorecard intent) cannot be cut by effort. |
| 63 | Assumption | "omp's `@smol` role alias resolves to a model the install's owner considers acceptable for the roles whose brief pins the cheaper model — `modelRoles.smol` is harness/user config, not kit-controlled (D-012)." | "Cheap" on omp is whatever the owner configured; the kit cannot know the step size. |
| 65 | Assumption | "Factory Droid's Spec Mode read-only clamp and no-nested-Task facts are stable …" (relies on `references/droid-modes.md`'s mode mapping) | Dangling pointer; re-verify note stands. |
| 70 | Assumption | "Claude Code: whether a spawn can override the registered `spec-developer` type's `model: sonnet` at spawn time … failing that, whether a general-purpose spawn takes a stronger model." | Route (i) of the round-4 step is unverified on Claude Code; no fact on Claude's handling of `effort:` either. |
| 71, 72, 73 | Assumption | Codex / Gemini CLI / ZCode: no kit agent type installed, "round 4 has route (ii) alone; nothing here records which model a … spawn runs on, nor whether one can be given a stronger model." | On these harnesses `model:`/`effort:` in a brief are inert; only the payload text and the session's own choice matter. |
| 74 | Assumption | OpenCode: "whether a spawn can override the registered `spec-developer` def's model — the generated defs omit `model`" | Same; opencode defs never carry effort either. |
| 75 | Assumption | omp: "whether a `task` spawn can override a registered agent's model — the developer's omp def is generated with `model: "@smol"` … and nothing here names the model or role alias one step above `@smol`." | The step-up alias on omp is undefined; `<model>+1` = `@smol+1`/`sonnet+1` has no known resolution. |
| 76 | Assumption | Kilo: "whether a task-tool spawn can override a registered subagent's model — the generated defs carry no model line" | as 74 |
| 77 | Assumption | Antigravity: "whether a spawn can override a registered persona's `model:` — the root `agents/` personas are byte-verbatim brief copies (`model: sonnet` on the developer)" | agy gets whatever the brief says, including any new key. |
| 78 | Assumption | "No runner on any harness resolves `<model>+1` … The kit only hands the token to the runner … in the tests only an `echo` runner stands in for one." Consequence: "a runner that passes the token through leaves the spawn to fail on the harness (the loop's exit 3 …), and one that drops it spends the round on the brief's own model, unreported." | The model step is honoured by convention only; a per-role effort would have the same standing unless a runner placeholder exists (none today). |
| 85 | Assumption | "A harness name passed with `--harness` and the brief's `model:` line describe what actually ran. Both describe the request … no harness surface reports the model it resolved for a spawn back to the kit, and the generated defs rewrite or drop the brief's line (opencode omits it, Droid forces `inherit` …; omp maps an explicit one to `@smol` …)" | Any model/effort decision is unobservable from the kit's own records; retro/scorecard comparisons across models are comparisons of requests. |

No row mentions `thinking-level`, `effort:`, or a Droid `complexity` value set.

## 8. Blast-radius recipe

Commands of record (AGENTS.md): `skills/<name>/tests/run.sh` ×7 · `tools/tests/run.sh` · `python3 tools/drift-check.py` (categories: contract, manifests, kit-rules, parity, diagrams, examples, personas, evals, descriptions) · `python3 skills/spec-design/scripts/check.py skills/spec-design/examples/mini-spec/specs/mini-spec` · `bash tools/sync.sh` then `bash tools/sync.sh --check` · `python3 tools/plugin-manifest.py [--check]`. Generators: `tools/kit-rules.py` (carriers), `tools/parity.py` (script replicas), `tools/omp-defs.py --skill-dir <d> --out <dir> [--only a.md]`, `tools/agent-defs.py --target {opencode|droid|kilo|agy} --skill-dir <d> --out <dir>`. None were run for this report.

### (a) A brief's `model:` changes (e.g. developer `sonnet` → `inherit`, or analyst → `inherit`, or a reader → `sonnet`)

Ordered file list:
1. `skills/<skill>/agents/<brief>.md` — frontmatter line only. If byte-shared (`analyst.md` in spec-define + spec-design; `auditor.md` in spec-design + spec-build) edit **both copies identically**: `tools/sync.sh:728-741 def_dedup_gate` refuses the install (`REFUSE archetype <base> — <skill>'s brief differs from <first>'s`) and `tools/tests/test_parity.py::ArchetypeParityTests::test_shared_briefs_identical_across_the_trio` goes red otherwise.
2. ADR(s), append-only: spec-design **D-097** (D-012/D-016/D-068/D-087 live there; use "model step" vocabulary per D-070, no model id per D-068 d4, no rewrite of D-012/D-016); spec-build **D-075** if the developer moves (D-051/D-052/D-055 are its adoption); spec-review **D-032** if a reader/fixer moves (D-012/D-016's reviewer lock requires "the same kind of explicit, reviewed decision"); spec-define **D-027** if the analyst moves (it ships the analyst but the decision record is spec-design's — record where D-012 is and cross-cite). Bump `skills/spec-design/decisions/INDEX.md:18` if you take D-097.
3. `HARNESS-FACTS.md` rows 34 (the omp rule), 70 (`model: sonnet` on the developer type), 75 (`@smol` on the developer's omp def), 77 (`model: sonnet` on the developer persona) — facts table text follows the code; cite the new test as evidence.
4. Tests that hardcode the value — update to the new decision, never delete: tools `test_omp_defs.py::ModelTierTests` (`test_tiered_set_matches_decisions_012_and_016`, `test_model_alias_is_quoted`, `test_non_tiered_roles_have_no_model_line`); spec-build `test_execute_gates.py::Gate011RunLedgerTests::test_emit_writes_one_wave_row_per_payload_with_the_requests_facts`, `::test_a_headless_run_leaves_the_whole_story_in_the_ledger`, `Gate009HeadlessExecuteTests::test_the_round_that_steps_the_model_needs_a_runner_naming_it`, `test_mark.py::RunLedgerTests::test_claim_appends_one_row_per_task_with_the_requests_facts` (developer); spec-design `test_graph.py::Exec006RunnerTemplateTests::test_each_placeholder_gets_a_real_value`, `RunLedgerTests::test_emit_writes_one_wave_row_per_payload_with_the_requests_facts`, `::test_the_sweep_joins_a_digest_to_the_wave_row_of_its_payload`, `::test_the_sweep_refuses_a_digest_whose_report_lacks_a_required_tool` (architect/tester); spec-discover `test_flow_contracts.py::PanelContractTests::test_panelist_brief_is_def_generator_compatible` (panelist); spec-review `test_review_orchestrator.py::JudgeBriefTests::test_reader_briefs_grant_files_only` (readers).
5. Regenerate committed surfaces: `python3 tools/agent-defs.py --target agy --skill-dir skills/<skill> --out agents` (root personas; `personas` drift category; `bash tools/sync.sh --check` byte-compares at :1352-1364). **No** `kit-rules.py`, `parity.py`, `plugin-manifest.py` or `hooks.py` change is needed — none reads the brief's frontmatter. If the new value is a new family alias (not `sonnet`), also: `rubrics/skills-and-agents-review-rubric.md` G6 text, `rubrics/kit-grading-rubric.md` A3 text, `tools/grade.py HARDCODED_MODEL`, `tools/tests/test_grade.py::test_hardcoded_model_detection`.
6. Machine-installed defs (omp/opencode/droid/kilo under `$HOME`) — only by `bash tools/sync.sh`; `--check` will report `DRIFT def`, `DRIFT omp def`, `DRIFT <tgt> def`, `DRIFT agy def` until then.
7. Verify: the two suites, `python3 tools/drift-check.py`, `python3 tools/plugin-manifest.py --check` (no-op), `bash tools/sync.sh --check`.
8. Release bookkeeping: `skills/<skill>/VERSION` + `CHANGELOG.md` entry per skill whose brief or ADR changed (RELEASE.md: patch/minor by work type).

If the change is `model: inherit` on the developer: the ledger/`{model}`/`Model:` line all keep working (`inherit+1` on round 4 — semantically odd but legal per D-087: "`inherit` when the brief names none … the same with `+1`"). If a reader gets an explicit model: omp renders it `@smol` (a step **down**), which is the opposite of D-012's intent — do not do this without first fixing §1.4 hazard 1.

### (b) `effort:` lines are added to briefs

1. Both copies if byte-shared (as (a) step 1).
2. ADR: there is **no governing ADR** — write a new one (spec-design D-097 for the trio; the owning skill's next number elsewhere) stating the effort ladder's vocabulary and its relation to the "effort tier" (always qualify, D-070). Record that D-012's `effort: low` on task-breaker was dropped unrecorded at the 2.0 leap.
3. `tools/tests/test_omp_defs.py::ModelTierTests::test_thinking_level_unaffected_by_model_tier` — **breaks on `effort: low`** for analyst/developer/architect/tester/auditor; rewrite it to the new decision (it currently encodes "no archetype carries `effort:`").
4. Effect per harness, unchanged tooling: Claude Code/agy carry the line as-is (Claude's honouring of it: UNVERIFIED — add a HARNESS-FACTS assumption row); omp renders `thinking-level: low` for `low` only; opencode/droid/kilo drop it. `effort: medium|high` is a **no-op everywhere** — do not add those before (c).
5. No engine/ledger change (no effort field exists; nothing reads it). No kit-rules/parity/manifest change. Regenerate agy personas; sync for omp defs; run both suites + drift-check + `sync.sh --check`.
6. Version + changelog per skill.

### (c) Tooling extension: `effort: medium|high` → omp `thinking-level`, and a per-role Droid `complexity`

Ordered file list:
1. **ADR first** (append-only): spec-design D-097 (omp mapping; amends nothing in D-012 except by addition) and, for Droid, a decision that says *where* a per-role `complexity` lives — D-015 ("Droid defs never pin models … cost tiers already ride the Task call's `complexity` argument") and D-017 ("Task `complexity` mirrors the briefs' `model:` frontmatter") forbid a def-level model; whether Droid def frontmatter accepts a `complexity` key is UNVERIFIED in-repo. The defensible carriers are (i) a payload header line like `Model:` (D-068 precedent, developer round 4 only today), or (ii) a `references/` table the orchestrator reads (the slot `droid-modes.md` used to fill). If the ledger should record effort: amend **D-075 (spec-design) and D-055 (spec-build)** — `LEDGER_FIELDS`/`PROVENANCE_FIELDS` are enumerated there.
2. `tools/omp-defs.py`: `render()` (:136-137) — replace `== "low"` with an explicit map (e.g. `{"low": "low", "medium": "medium", "high": "high"}`), decide the behaviour on an unknown value (refuse > drop); docstring :37. UNVERIFIED: omp's accepted `thinking-level` vocabulary beyond `low`.
3. `tools/agent-defs.py`: `render_droid` — only if step 1 chooses a def-level carrier; `test_names_valid_and_model_inherits` keeps holding as long as `model: inherit` stays. If the carrier is a payload line instead: `skills/spec-design/scripts/graph.py` (master) `build_payload` header + a new `WrittenPayload`/runner placeholder (e.g. `{effort}`) in `substitute()` and the CLI help; then `python3 tools/parity.py` to replicate into spec-define/spec-build.
4. If ledger: `skills/spec-design/scripts/specstate.py` `LEDGER_FIELDS`, `PROVENANCE_FIELDS`, `provenance_line`, `_provenance_verifies`; `graph.py:1964-1970` and `mark.py:488-497` pass `effort=`; `python3 tools/parity.py`; `retro.py` table (spec-build). Existing committed spec ledgers' provenance lines keep the old grammar — the verifier must accept both.
5. Tests: `tools/tests/test_omp_defs.py` (rewrite `test_thinking_level_unaffected_by_model_tier`; add medium/high/unknown cases; extend `staged_archetypes` to the other four skills so a tiered/effort brief there is seen); `tools/tests/test_agent_defs.py` (droid cases); spec-build `test_mark.py::RunLedgerTests::test_claim_appends_one_row_per_task_with_the_requests_facts` (exhaustive key order), `test_execute_gates.py::Gate011RunLedgerTests` and `Gate009HeadlessExecuteTests` (runner placeholder), spec-design `test_graph.py::RunLedgerTests`, `Exec006RunnerTemplateTests`.
6. Docs: `README.md:321-323` (omp derivation sentence) and `:512-513` (frontmatter grammar), `HARNESS-FACTS.md:34` (+ a new Droid row replacing the dangling `droid-modes.md` references at :36/:65), `GLOSSARY.md` (a row for the agent-level effort concept — none exists; keep `effort tier` qualified), `tools/grade.py` if effort names should be graded (today `effort:` is invisible to the grader).
7. Regenerate/verify: `python3 tools/kit-rules.py` (only if `rules/agent-limits.md` gains an effort sentence), `python3 tools/parity.py`, `python3 tools/agent-defs.py --target agy … --out agents`, `python3 tools/plugin-manifest.py` (no-op), then `tools/tests/run.sh`, the seven `skills/<name>/tests/run.sh`, `python3 tools/drift-check.py`, `bash tools/sync.sh` + `--check`.

Silent-drop hazards to close in the same change (anything left open makes a new value a no-op or a wrong value):
- `tools/omp-defs.py:129-130` — any non-`inherit` model → `@smol` (a step up written as `opus`/`haiku`/provider id becomes a step down; also G6/A3-penalised).
- `tools/omp-defs.py:136` — `effort:` survives only as exactly `low`.
- `tools/agent-defs.py:154-183` — `model`/`effort` parsed (:139) and never rendered; Droid forced to `model: inherit`.
- Both parsers — every key outside {model, tools, effort} ignored, `disallowedTools` included.
- `specstate.ledger_row` — `KeyError` on an unlisted field: not silent, but blocks an `effort` ledger field until D-075/D-055 are amended; `test_mark.py` pins the key order.
- `graph.substitute` — no `{effort}` placeholder: a runner cannot be told an effort today.
- `tools/grade.py HARDCODED_MODEL` — catches only its six patterns; `effort:` unseen.
- `tools/tests/test_omp_defs.py::staged_archetypes` — tier/effort assertions cover the trio only; the D-016 "reviewer lock" survives only as `JudgeBriefTests::test_reader_briefs_grant_files_only` (six readers; **the fixer's model is unpinned**).
- `tools/tests/test_agent_defs.py::OpencodeDefsTests` — no model assertion at all.
- Byte-shared briefs — one-copy edits refuse the install (`def_dedup_gate`) and fail parity.
- Stale/inconsistent pointers to fix alongside: `skills/spec-design/decisions/INDEX.md:18` ("D-097 is the latest" with no such file), HARNESS-FACTS:36/:65 and D-017 → `references/droid-modes.md` (missing).

## 9. Open questions for the owner

1. **Ladder vocabulary.** The ADRs forbid model ids in the kit, and omp collapses every explicit value to `@smol`. Today the tooling can express exactly three things per role: `inherit` (no line), "explicit" (= one step **down** on omp, the literal name on Claude/agy, nothing on droid/opencode/kilo/zcode), and `<model>+1` on the developer's round 4 via `{model}`. Is the decision a two-level ladder (cheap / flagship) or more? More than two levels needs (c) plus an omp step-up alias that HARNESS-FACTS:75 says nothing names.
2. **Is `effort` wanted at all?** It has no ADR, no feeding brief, one negative test, a `low`-only render, and no evidence Claude Code honours `effort:` in agent frontmatter. If yes: which values, and should omp-defs refuse unknown values instead of dropping them?
3. **Where does a per-role Droid `complexity` live?** Not in the def (D-015/D-017), not on a Task call the kit never issues. Candidates: a payload header line (the `Model:` precedent, round 4 only today) or a reference table (the slot `droid-modes.md` left empty). D-017's "cheap tier maps to `light`" is the only mapping text that survives; the other values are UNVERIFIED.
4. **Should the ledger record effort / the step?** Field set is closed (D-075/D-055). Without it, retro and the model-scorecard intent can compare `model:` lines only, never effort or the `+1` round.
5. **Per-lens model for the architect?** D-036 folded task-breaker's cheap tier into designer (inherit) because one brief = one archetype; a cheap `tasks` lens with a flagship `tech`/`plan` is inexpressible in frontmatter. Is the volume argument (D-016) strong enough to revisit via a payload-level signal?
6. **Test coverage of the tier.** Should the tiered-set/effort tests stage all seven skills' briefs (today: the trio + spec-review readers), and should the fixer's `model: inherit` be pinned like the readers' (D-016's "lock test narrows to reviewer only" never covered it)?
7. **D-016's assumptions** — "tasks are commit-sized by construction" and "a wrong implementation is caught mechanically" — were priced before D-068/D-087 showed the step-up rung was not real. Should the developer's cheap tier be re-priced against the ledger (fix-round rate by model) before changing it, per the model-scorecard intent?
8. **Housekeeping that a change should sweep up:** the stale `INDEX.md:18` "D-097 is the latest" line; the dangling `droid-modes.md` pointers (HARNESS-FACTS:36/:65, D-017); the unrecorded removal of `effort: low` at the 2.0 leap; a GLOSSARY row for an agent-level effort concept (none exists).
