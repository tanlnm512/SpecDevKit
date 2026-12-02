# A3 — Kit conventions and eval staleness (Wave A)

_Persisted by the orchestrator on 2026-12-02 from the A3 agent's inline report (the read-only agent's own file write was blocked by the approval gate). Anchors are at HEAD 66610a0; paths relative to `/Users/lnmtan/Projects/others/SpecDevKit`._

## 1. Eval staleness (spec-design D-067)
- **Stamp inputs:** `tools/evals.py:52-53` `SURFACE_PARTS = ("SKILL.md", "agents", "commands", "contracts", "gates", "protocol", "references", "scripts", "templates")`. Not hashed: `VERSION`, `CHANGELOG.md`, `decisions/`, `evals/`, `observations/`.
- **Hash and state:** `surface_hash()` at `:173-189` (sha256, first 12 hex); `SURFACE_LINE` at `:54` is `^- surface: ([0-9a-f]{12})$`; `latest_result()` at `:192-203` returns `none` / `unstamped` / `fresh` / `stale`.
- **D-067 text** (`skills/spec-design/decisions/067-*.md`):
  - `:14-17` "A stale result is deleted from `evals/results/`. ... Nothing is restamped or re-dated — a re-run records a new dated file, as before."
  - `:22-23` "Removal stays out of the gate".
- **What fails on staleness:** nothing mechanical. `evals.py list` only reports; `tools/grade.py` S4 counts results by existence. The only gate is prose, `RELEASE.md:76-80`: "A changed panel brief, gate, or report contract without a matching eval result is a release blocker."
- **Pin test:** `tools/tests/test_evals.py:168-178` — editing `evals/cases.md` stays `fresh`; editing `SKILL.md` turns `stale`.
- **be29197** `chore(evals): remove the seven results the round staled (D-067)`: 7 files, 152 deletions — `2026-11-25-e{7,8,9}.md` (spec-build) and `2026-11-25-r{1,2,3,4}.md` (spec-release).
- **cde37dc** `chore(evals): re-record the seven results fresh on the round's surface`: 9 files, 193 insertions — seven `2026-11-27-*.md` results plus `skills/spec-build/observations/open-items.md` and `skills/spec-release/observations/open-items.md`. Removal and re-record are separate commits.
- **Current state** (`python3 tools/evals.py list`, 34 cases):

| Skill | Results | State |
|---|---|---|
| spec-build | e4-e6 (10-27), e7-e9 (11-27) | e7-e9 `fresh`, rest `unstamped` |
| spec-release | r1-r4 (11-27) | `fresh` |
| spec-define, spec-design, spec-discover, spec-review | various October files | all `unstamped` |
| spec-ship | none | `none` (s1-s5) |

- Only the seven 2026-11-27 files can go stale. A brief edit in spec-design, spec-review or spec-define leaves no staleness signal.

## 2. ADR format
- **Header:** `# D-NNN: <lowercase sentence>` only — no status or date field. File name is `NNN-<kebab>.md`.
- **Layout:** context paragraph, `**Decision**:` or `**Decision** (<amendment>):`, numbered items with bold lead sentences, `**Consequences**:` ending in "The cost if wrong: ..." plus the pinning test name.
- **Amendment forms:**
  - `**Decision** (amends D-055 decision 3 — ...)` — spec-build D-074:9
  - `**Decision** (canonical for the kit; adopted in spec-build D-062 and spec-ship D-010; amends D-074 §2)` — spec-design D-096:13-14
  - `Amends D-029.` as first prose line — spec-review D-031:3
- **Cross-skill references** use `spec-design D-NNN`, because numbering is per skill and collides.
- **Highest per skill:** spec-discover D-013 · spec-define D-026 · spec-design D-096 · spec-build D-074 · spec-review D-031 · spec-ship D-010 · spec-release D-008. Next free: D-014, D-027, D-097, D-075, D-032, D-011, D-009.
- **Numbering gap:** spec-design has no D-094 (093, 095, 096 present), like the recorded D-077 gap.

## 3. spec-design decisions/INDEX.md
- 18 lines; it indexes only the split-era duplicate numbers D-002/003/005/006.
- `:5` "`D-077` was never recorded — a gap in the numbering, not a missing file."
- `:18` "New decisions continue from the highest number (D-097 is the latest)." — confirmed stale; the highest file is D-096.
- No test pins this file; only spec-design, spec-release and spec-ship have an INDEX.md.

## 4. VERSION and CHANGELOG
- **VERSION:** one bare SemVer line; spec-build `0.3.0`, the others `0.2.0`.
- **RELEASE.md § 2 (:23-30):** bump VERSION and the SKILL.md frontmatter `metadata.version`; "The VERSION file is the source of truth"; ask "minor or patch?".
- **RELEASE.md § 3 (:34-39):** prepend `## <version> — <date>`; a paragraph "starting exactly with `Migration:`"; entries are append-only.
- **CHANGELOG shape (all seven):** `# Changelog — <skill>` (:1), "Release history." paragraph (:3-6), newest `## x.y.z — date` (:8), summary paragraph, bullets, `Migration:` paragraph.
- **Tests (`tools/tests/test_manifests.py`):**
  - `FM_VERSION = ^  version: "(.+)"$` (:14); `test_version_file_matches_skill_md_frontmatter` (:36); `test_plugin_json_matches_version_and_name` (:47)
  - `CHANGELOG_HEADING = ^## (\d+\.\d+\.\d+)` (:16); `test_changelog_head_is_the_version_file_version` (:63)
  - `test_current_entry_carries_a_migration_note` (:74) requires `^Migration:` as its own paragraph
- `tools/release.py` does not exist; release tooling is in `skills/spec-release/scripts/release.py` (not opened).

## 5. HARNESS-FACTS.md (87 lines)
- **Tables:** `## Verified facts` (:20) with `| Fact | Consequence | Evidence |` (:22-23); `## Open assumptions` (:55) with `| Assumption | Relied on by | How to verify |` (:57-58).
- **Adding a row (:11-18):** "A fact enters only with its evidence, named in the row ... An assumption ... leaves the table only when a test or a recorded run establishes it".
- **Row :34 (fact, omp):** "`model: inherit` or absent → no model line ...; any explicit model in a brief's frontmatter → `model: "@smol"` ... The model step is decided once in the briefs (D-012/D-016)". Evidence: `test_omp_defs.py ModelTierTests::test_tiered_set_matches_decisions_012_and_016`, `::test_model_alias_is_quoted`, `::test_non_tiered_roles_have_no_model_line`.
- **Row :36 (fact, Droid):** "droid defs never pin models ... The Droid adaptation lives in `references/droid-modes.md`, not SKILL.md; model steps ride the Task call's `complexity` argument". Evidence: spec-design D-017, D-015; `test_agent_defs.py DroidDefsTests::test_names_valid_and_model_inherits`.
- **Row :39 (fact, picker):** structured question tool, "The kit names no harness in its prose"; evidence spec-define D-019, spec-discover D-008, `contracts/run.md`.
- **Row :65 (assumption):** "Droid Spec Mode read-only clamp and no-nested-Task facts are stable across harness updates"; "Relied on by" is "`references/droid-modes.md`'s mode mapping and the mission skeleton."
- **Rows :70, :75, :77 (assumptions):** spawn-time model override unverified on Claude Code, omp and agy. Each cites "a round-4 payload's `Model:` line (spec-design D-068) is honored by route (i), the spawn-time override, else by route (ii)". :75 says "nothing here names the model or role alias one step above `@smol`".
- **Row :78 (assumption):** "No runner on any harness resolves `<model>+1`" (spec-design D-087); only an `echo` runner in tests.
- **Row :85 (assumption):** "`--harness` and the brief's `model:` line describe what actually ran. Both describe the request ... omp maps an explicit one to `@smol` ... the ledger still records the line."
- **Dangling pointer confirmed:** `references/droid-modes.md` does not exist anywhere in the repo (cited only at :36 and :65).
- **No test pins HARNESS-FACTS lines**; only prose citations at `tools/drift-check.py:371` and `tools/hooks.py:6, :595`.

## 6. GLOSSARY.md (215 lines)
- **Rule (:3-7):** "when a new term stabilizes, add it here instead of redefining it inline. Each entry names its canonical home — this file routes, it does not arbitrate".
- **Table:** `| Term | Means | Canonical home |`; sections at :11, :37, :98, :116, :133; `## Terms to avoid` :152; `## Flagged ambiguities (resolved)` :195.
- **:45 contract tier:** "`tier` alone always means this: the `**Effort**` header's value is the *effort tier*, and a model's strength is a model step".
- **:46 model step:** "a model's strength relative to the brief's `model:` line ... a step relative to the brief's own model, never a model id ... Not a tier".
- **:58 frontier:** "every graph node that is ready and not done; the only scheduler". :184-187 adds "schedules by frontier and waves, never by a stage ladder". The word is taken, which is why it cannot label a model step.
- **:139 ADR:** "every divergence from a doc contract gets its own entry (C-05)".
- **:141 eval result:** "never restamped, removed once stale (D-067)".
- **:212-215:** "Byte-identical pairs ... are edited in every copy at once or regenerated from source".
- **Missing rows:** `inherit`, `@smol`, `effort:`, reasoning effort, and the economy / standard / step-up labels.

## 7. README.md (620 lines)
- **Headings:** `## Harness support` :142 · `## Install (manual, vendored copy)` :292 · `## Adding a skill to this repo` :502 · `## Repository layout` :545 · `## Development` :593.
- **:318-324 omp derivation:** "the generator derives omp's `tools:`/`model:`/`thinking-level:` by parsing each role's own Claude-side `tools:`/`model:`/`effort:` directly; no per-role table to maintain".
- **:334-335 Droid:** "`model: inherit` always — model steps ride the Task `complexity` argument, not the def".
- **:511-517 frontmatter grammar:** "Claude-style frontmatter (`name`, `description`, `model`, `tools`, optionally `effort`, `disallowedTools`)".
- **:137-138:** "effort tier" there is the contract `**Effort**` header, not reasoning effort.

## 8. rubrics
- **Files:** `rubrics/kit-grading-rubric.md`, `rubrics/skills-and-agents-review-rubric.md`.
- **A3:** `kit-grading-rubric.md:69` `| A3 | Cost tiering & portability | 15 | 10 | 5 |`; rule at `:122-126`: "10 minus 3 per hardcoded provider-specific model name in frontmatter (`opus`, `haiku`, `gpt-*`, `glm-*`, `gemini-*`, `claude-*`), floor 0. `sonnet` is exempt".
- **G6:** `skills-and-agents-review-rubric.md:83` `| G6 | Portability and model tiering | 10 | 10 | 0 |`; same rule at `:134-137`.
- **HARDCODED_MODEL:** `tools/grade.py:73-77`, regex `^model:\s*(opus|haiku|gpt-[\w.-]*|glm-[\w.-]*|gemini-[\w.-]*|claude-[\w]*)\s*$`, applied at `:371`. Pinned by `test_grade.py::HelperTests::test_hardcoded_model_detection` (per wave1 x1).

## 9. Commit messages
- **Form:** `type(scope): lowercase sentence`, with ADR ids in parentheses and `(#N)` on squash-merges.
- **Scopes seen in the last 40:** `kit`, `evals`, `release`, `plans`, `core`, `schemas`, `approvals`, `sync`, `engine`, `execute`, `review`, `spec-design`, `spec-build`, `spec-ship`. No `tools` scope.
- **Examples:** `chore(evals): ...` · `test(approvals): ...` · `chore(release): bump the seven skills (minor)` · `fix(kit): ...` · `feat(review): ...` · `docs(kit): ...`.

## 10. Friction beyond the wave1 analysis
- **Tier set is a literal:** `tools/tests/test_omp_defs.py:97-102` asserts `tiered == {"spec-analyst", "spec-developer"}` for every brief with `model` set and not `inherit`. Any brief moving off `inherit` fails it.
- **`@smol` exact match:** `:104-110` asserts `'model: "@smol"'` on the analyst render.
- **No thinking-level:** `:117-130` — analyst, developer, architect, tester, auditor must render no `thinking-level:`; comment `:127` "no archetype carries `effort:`". omp-defs maps only `effort: low` (`tools/omp-defs.py:136-137`); medium/high are dropped silently.
- **Literal `model: inherit`:** asserted at `skills/spec-review/tests/test_review_orchestrator.py:1033` (every reader brief), `skills/spec-discover/tests/test_flow_contracts.py:92` (panelist), `tools/tests/test_agent_defs.py:192-200` (Droid).
- **Parity twin:** `tools/tests/test_parity.py:58-69` sha256-compares `agents/analyst.md` (spec-define, spec-design) and `agents/auditor.md` (spec-design, spec-build); `:50-56` pins the exact file set.
- **Generated personas:** root `agents/*.md` are byte-verbatim brief views; drift-check personas at `tools/drift-check.py:262-290` fails on any brief edit until `agent-defs.py` is re-run.
- **`sonnet` fixtures in skill tests:** `skills/spec-build/tests/test_execute_gates.py:1175, :1186, :1333, :1396-1419`, `test_mark.py:1004, :1066`, `test_claim_registry.py:502`, `test_run_budgets.py:359`, `skills/spec-design/tests/test_digests.py:382`. They hardcode `"sonnet"` and `sonnet+1`.
- **`Effort:` is taken in the engine:** `graph.py:1297` (all three copies) writes `- Effort: standard — ONE spawn authors ...`; `specstate.py:74` comments "never an effort".
- **Briefs today:** `model: sonnet` on `skills/spec-build/agents/developer.md:10`, `skills/spec-define/agents/analyst.md:13`, `skills/spec-design/agents/analyst.md:13`; `model: inherit` on the other 14; no `effort:` anywhere.

## Conventions checklist
1. Edit briefs under `skills/<skill>/agents/`, never the root `agents/` view; re-run `agent-defs.py` before `drift-check.py`.
2. Change both copies of a shared brief (analyst, auditor) in one commit.
3. `sonnet` is the only sanctioned alias; provider ids cost 3 rubric points (A3, G6) and trip `HARDCODED_MODEL`.
4. `effort: low` on the five staged archetypes fails `test_thinking_level_unaffected_by_model_tier`; medium/high are silently dropped today.
5. A tier-set change rewrites `test_tiered_set_matches_decisions_012_and_016` and `test_model_alias_is_quoted`, and the ADR must cite D-012/D-016.
6. Keep a literal `model: inherit` on review readers, the panelist and Droid defs.
7. New ADR: `# D-NNN: sentence`, `**Decision** (amends D-xxx decision n):`, `**Consequences**` with cost-if-wrong and the pinning test; then advance `INDEX.md:18`.
8. Vocabulary: "model step" for strength, "tier" only for the contract tier, "frontier" only for the scheduler.
9. A HARNESS-FACTS fact needs a test, ADR or eval in its evidence cell; :36 and :65 must lose `droid-modes.md`.
10. Update `README.md:318-324` and `:511-517` only if the grammar changes.
11. After touching a hashed part: `evals.py list`, delete `stale` files without editing them, re-record via `evals.py validate`, findings to `observations/open-items.md`. This bites spec-build e7-e9 and spec-release r1-r4 only.
12. Bump VERSION, the `  version: "x.y.z"` frontmatter line, and prepend a CHANGELOG entry with a `Migration:` paragraph; run `plugin-manifest.py`.
13. Run all seven skill suites, `tools/tests/run.sh`, `drift-check.py`, the docset check, and `sync.sh --check`.
14. Commits: `docs(...)` for ADRs, `feat|fix(kit)` for generator and tests, `chore(evals)` twice (remove, then re-record), `chore(release)` for the bump; commit only on the user's ask.
15. Per `RELEASE.md` § 7, list the unproven assumptions (:70, :75, :77, :78, :85) in the PR.

## Design questions for the orchestrator
1. **One ADR or several?** Follow D-096 (spec-design canonical plus an adoption ADR per skill), or a spec-design-only record cited from each CHANGELOG?
2. **Where does the ladder live?** A table in `omp-defs.py` and `agent-defs.py`, or still brief-driven with the test's literal set rewritten? The omp step-up alias is unnamed (`HARNESS-FACTS:75`).
3. **Does `effort:` get a full mapping?** That flips `test_thinking_level_unaffected_by_model_tier`. Or is effort carried only in the payload, under a head that is not the bare `Effort:` at `graph.py:1297`?
4. **Is the eval re-record in scope?** Removing e7-e9 and r1-r4 needs live sessions with independent judges. Otherwise they stay `none` and grade S4 drops.
5. **Who fixes `INDEX.md:18` and the two `droid-modes.md` pointers?** Same commit as the ADR, or a separate `docs(kit)` cleanup first?

## Confidence and gaps
- **High** on items 1-9: quotes were read on this tree, and eval states come from running `evals.py list`.
- **Medium** on "no test pins INDEX.md or HARNESS-FACTS": grepped `tools/`, `tools/tests/` and spec-design's tests and scripts only.
- **Not verified:** `skills/spec-release/scripts/release.py` was not opened; `tools/tests/test_release.py` was not read in full.
- **Not checked:** whether an `observations/open-items.md` or the untracked `plans/model-effort-matrix.md` already tracks the D-097 or droid-modes items.
- **Row quotes:** rows :70, :75, :77, :78 and :85 were read in full, but were trimmed in the agent's summary; read the line before editing it.
