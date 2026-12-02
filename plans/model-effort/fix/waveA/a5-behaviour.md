# A5 — Five kit behaviour changes, scoped to text, pins and ADRs (Wave A)

_Persisted by the orchestrator on 2026-12-02 from the A5 agent's inline report (the read-only agent's own file write was blocked by the approval gate)._

## 10-line summary

1. **Wave width:** the only instruction pin is `skills/spec-build/SKILL.md:157-158` ("Spawn exactly the emitted payloads in ONE message"); no test, eval case or command file pins it. The lowercase form is `graph.py:2614` (parity closure, master spec-design), pinned by prefix only at `skills/spec-design/tests/test_graph.py:1818`.
2. **K proposal:** `WAVE_WIDTH = 5` in `specstate.py` beside `BUDGET_SPAWNS`/`BUDGET_MINUTES` (`:862-863`), a `--wave-width N` flag on `graph.py`, and a chunked spawn. The wave stays emitted and claimed whole, so budgets and `claim --wave` do not move. ADR: spec-build D-075, plus a spec-design engine record (D-097).
3. **Pause:** the retry rule lives at `SKILL.md:191-200` (mirror) and `rules/engineering-rules.md:41-45` (canonical: "pausing between tries", unnamed). It says nothing on timing. Proposal: a "cooldown pause" (the error's interval, else 1 min then 5 min, printed as `cooldown: <duration>`). ADR: spec-build D-076. Regenerate both carriers with `tools/kit-rules.py`.
4. **Confirmer cap:** "one independent confirmer per kept finding" is at `skills/spec-review/contracts/run-sequence.md:127`, with step 5 at `:147-149` and `SKILL.md:258-260`. No test pins it. Proposal: batches of 5 in § Mode, an optional `confirm_batches` field in the oracle's `crosslens` result. ADR: spec-review D-032.
5. **Researcher brief:** `skills/spec-discover/agents/` holds only `panelist.md`; the brief-less spawn is named at `SKILL.md:96-98` and `contracts/run.md:45-47`. Adding `researcher.md` needs the root `agents/researcher.md` persona (drift-check `:261-290`), a new test beside `test_flow_contracts.py:87-95`, the `tools/grade.py:79-95` section grammar, the `AGENTS.md:51-55` list, a CHANGELOG/VERSION bump, and spec-discover D-014. `plugin-manifest.py` and `test_parity.py` SHIPPED need no edit.
6. **Two corrections to the brief:** spec-discover has no `decisions/INDEX.md`, and no brief in the kit has an `effort:` key (the parser tolerates it at `tools/agent-defs.py:139`, but nothing is known to consume it).
7. **Light form:** the contract is `skills/spec-build/contracts/delivery-pass.md:69-79`; spec-build ships only `developer.md`, `auditor.md`, `protocol/shared-protocol.md` (`tools/tests/test_parity.py:43-44`). Option (a) twins needs `protocol/panel-protocol.md` too, because each lens brief cites it (`spec-review-correctness.md:33-35`). SKILLS order is alphabetical (`tools/sync.sh:664-668`), so (a) makes spec-build the owner of `spec-review-*.md` in flat def roots.
8. **Fix-round step rule:** `SKILL.md:228-229` and `rules/agent-limits.md:20-21` say "Rounds 1–3 run on the brief's model", and `SKILL.md:222-226` allows continue or re-spawn without naming the step. Home for the rule: `SKILL.md` plus one bullet in `contracts/execution.md` § Fix rounds. ADR: spec-build D-078. No engine change.
9. **Four carrier facts:** the lines that leave them open are `run-sequence.md:126-129` and `:147` with `review_orchestrator.py:1621-1623` (triage in fast mode), `:122`, `:152-154` and `panel.md:191` (fix-review triage), and `delivery-pass.md:72-79` (what the light form replaces, which diff). ADRs: spec-review D-033, spec-build D-079.
10. **Confidence:** high on quoted anchors and the pin lists for 1a, 1b, 3 and 5a; medium on change 2 (the rest of `review_orchestrator.py` is unread). No suite was run.

---

Repo `/Users/lnmtan/Projects/others/SpecDevKit`, branch main, HEAD 66610a0. Anchors were read in the working tree on 2026-12-02. READ-ONLY pass: nothing in the repo was modified. Vocabulary: model step ladder economy / standard / step-up; effort low / medium / high. Verbatim quotes keep the kit's own words.

Facts that cut across all five:

- **ADR numbering** is per skill, file prefix `NNN-slug.md`. Highest today: spec-build D-074, spec-design D-096, spec-discover D-013, spec-review D-031, spec-define D-026, spec-ship D-010, spec-release D-008.
- **Parity closure:** `graph.py`, `specstate.py`, `mark.py`, `digests.py` are mastered in `skills/spec-design/scripts/`. Replicas in spec-build and spec-define must stay byte-identical (`tools/parity.py`, pinned by `tools/tests/test_parity.py:71-79`).
- **SKILL.md carries no `D-###`;** ids go in contracts, briefs and rules.
- **`effort:` is a new key.** `tools/agent-defs.py:139` parses `model`, `tools`, `effort` and ignores other keys.
- **Sync order** is alphabetical (`tools/sync.sh:664-668`); the dedup gate at `:723-742` makes the first skill the owner of a shared basename (later skills: rc 3 skip if identical, rc 4 REFUSE if different).

## Change 1 — spec-build wave width and a named pause

### 1a. Wave width

**(i) Current text**

- `skills/spec-build/SKILL.md:157-158`:
  > 2. Spawn exactly the emitted payloads in ONE message — one developer
  >    each; deferred and chained tasks come up on a later emit.
- `SKILL.md:142`: "The engine picks the wave, not you".
- `SKILL.md:152-156`: step 1 claims the whole wave: "Run the `mark.py claim --wave` line the emit prints — it claims exactly the emitted payloads' tasks".
- `SKILL.md:85`: the only width control today: "runner runs the payloads (batched `--parallel N`) → `mark.py land` for each task whose digest reports implemented".
- `SKILL.md:90-94`: "Two run budgets bound it — 30 spawns and 120 minutes by default; … with `--budget-spawns N` and `--budget-minutes N` to raise, lower or lift one with `0`".
- `skills/spec-build/scripts/graph.py:2614-2615`:
  > print("wave emitted — spawn these payloads in one message "
  >       f"({how}), then re-run")
- `graph.py:3365`: `--parallel`, default 1. `:3416-3419` refuses it without `--run`. It batches only the headless runner (`:2329`).
- `skills/spec-build/scripts/specstate.py:862-863`: `BUDGET_SPAWNS = 30`, `BUDGET_MINUTES = 120`. Same lines in the spec-design master.
- `skills/spec-build/contracts/execution.md` states no wave width. `:1-8` says the contract "arbitrates"; `:105` re-spawns task by task.
- Budget ADRs: spec-design D-080 (canonical), spec-build D-059 and D-069.

Pins:

- `grep -rn "ONE message" skills/ tools/` gives one instruction hit, `SKILL.md:157`. The others are spec-design `SKILL.md:123` and spec-design eval files (out of scope).
- The lowercase emit line is pinned only by prefix (`test_graph.py:1818`: `"wave emitted — spawn these payloads"`).
- No spec-build test, eval case, command file or tools test pins "ONE message" or "exactly the emitted payloads".

**(ii) Proposed wording**

```python
WAVE_WIDTH = 5   # payloads per spawn message; the wave itself is unchanged
```

- **Where K lives:** `specstate.py`, beside the budgets (edit the spec-design master, then `python3 tools/parity.py`).
- **How a run sets it:** `graph.py --wave-width N`; `0` lifts the bound. The emit line prints it.
- **What does not move:** the wave is emitted and claimed whole; only the spawn is chunked.

Text changes:

- `SKILL.md:157-158` → "2. Spawn the emitted payloads **at most 5 per message** (default; the emit line says how many messages) — one developer each — and start the next message as one lands. Deferred and chained tasks come up on a later emit."
- `graph.py:2614` → `wave emitted — spawn these payloads at most {K} per message ({n} message(s)), then re-run`.
- `SKILL.md:90-94` gains: "and one width bound — at most 5 payloads per spawn message (`--wave-width N`, `0` for none)".
- `contracts/execution.md` gains § Wave width: "A wave is claimed whole and spawned in messages of at most `WAVE_WIDTH` payloads; a task released for a spawn that did not answer is re-spawned in the next message of the same wave, never a new wave."

Not recommended: reusing `--parallel`. It is headless-only and `--run`-gated, so two refusals and `test_execute_gates.py` (`--parallel 2`) would change.

**(iii) Pins**

- `skills/spec-design/tests/test_graph.py:1818`: prefix survives; add an assert on the suffix.
- `tools/tests/test_parity.py:71-79`: closure byte-identity.
- `skills/spec-build/tests/test_run_budgets.py:295, 327` (wave refused or stopped whole): must stay green.
- `tools/tests/test_kit_rules.py:112-131`: only if K is also stated in `rules/agent-limits.md`.
- New test: the emit line names K and the message count; `--wave-width` is refused without `--run` or below 0.

**(iv) ADR — spec-build D-075: a wave spawns at most five payloads per message**

> **Context**. The execute round said "Spawn exactly the emitted payloads in ONE message". A wide frontier put every developer spawn in one harness message, and a provider rate limit failed several at once, each read as a call that did not answer (D-049). The only width control was `--parallel`, which batches the headless runner and is refused under the print runner.
> **Decision**. (1) `WAVE_WIDTH = 5` in `specstate.py`; the emit line states it and the number of messages. (2) SKILL.md step 2 reads "at most K per message". (3) The wave, its claim and the budgets are unchanged; only the spawn is chunked. (4) `--wave-width N` sets it per run, `0` lifts it. Canonical engine record: spec-design D-097.
> **Consequences**. A rate-limited message costs at most 5 spawns; a wide wave lands in several messages, so `mark.py land` runs per digest as today. The cost if wrong: a slower wide wave on an unlimited harness — the flag lifts it.

### 1b. Named pause before re-spawning a rate-limited task

**(i) Current text**

- `SKILL.md:191-200` (orchestrator's mirror):
  > **A spawn that did not answer is not a failed implementation**: when a developer
  > session is lost, rate-limited or times out, the task's acceptance
  > commands did not fail — nothing ran. Release the claim
  > (`mark.py release <spec> T### --reason "blocked: <tool> did not answer: <what>"`),
  > spawn the task again, and count the retries: three per task, then
  > stop and tell the owner which task, which error and how many times.
  > A fix round opens only on failed implementation, a red acceptance
  > command or proof that ran, or an auditor BLOCK — never on a call
  > that did not answer or a refusal by policy.
- Canonical rule, `rules/engineering-rules.md:41-45`:
  > - **Wait, then retry**: the tool itself did not answer. A rate limit, a
  >   timeout, a dropped connection, a prompt nobody answered. Nothing in your
  >   work is wrong. Run the same call again up to three times, pausing
  >   between tries; if it still does not answer, stop and report
  >   `blocked: <tool> did not answer: <error>`. Never turn it into a result.
- **Carriers:** generated into `skills/spec-build/agents/developer.md` and `skills/spec-review/agents/spec-review-fixer.md` by `tools/kit-rules.py`. Hand-carried in `spec-review-confirmer.md` and `spec-review-verifier.md` ("## Refusals and failed calls").
- `GLOSSARY.md:33` (Wait, then retry): no pause named.
- **ADRs:** spec-build D-049, decision 3: "The retry bound (three) lives in the rules text itself, not in `rules/agent-limits.md` … No engine counts a spawn's retries". spec-review D-025 is the fix loop's mirror.
- **What it says about a failed call:** nothing on timing. "Release the claim … spawn the task again" has no interval.

**(ii) Proposed wording**

- `rules/engineering-rules.md:41-45`, appended to the bullet:
  > A rate limit takes a **cooldown pause** before the retry: the interval the error
  > names, otherwise one minute before the second try and five minutes before the
  > third; say `cooldown: <duration>` in your run output, never a bare re-spawn.
- `SKILL.md:191-197`, after "spawn the task again": "— after a cooldown pause when the spawn was rate-limited (`rules/engineering-rules.md` § Refusals and failed calls: the interval the error names, else one minute, then five; print `cooldown: <duration>`)".
- `GLOSSARY.md:33` gains the term.
- No engine change; no `agent-limits.md` entry (`:7-10`: engine-enforced numbers only).

**(iii) Pins**

- `tools/tests/test_kit_rules.py:45` (`blocked: <tool> did not answer`) and `:105-109` (three kind names, "up to three times") survive.
- Regenerate both carriers with `tools/kit-rules.py`; drift-check kit-rules is at `tools/drift-check.py:13-14`.
- The confirmer and verifier copies are hand-carried; edit them in the same commit.
- `test_kit_rules.py:165-170`: discover carries no rules.

**(iv) ADR — spec-build D-076: a rate-limited re-spawn takes a named cooldown pause (amends D-049's mirror)**

> **Context**. D-049 made a spawn that did not answer no failed implementation and bound its retries at three, but named no interval. A rate-limited provider was re-hit immediately, and each re-hit spent one of the three tries.
> **Decision**. The kit-wide "Wait, then retry" rule names a **cooldown pause** — the interval the error names, else one minute then five — and the orchestrator's mirror cites it and prints `cooldown: <duration>`. The bound stays three and stays unenforced.
> **Consequences**. A rate limit costs minutes, not retries. The cost if wrong: a longer retry-after is waited twice — the error's interval wins by the wording.

**(v) Risks**

- Nothing checks the chunked spawn; the emit line is the only prompt.
- A mid-wave `mark.py land` releases chained dependants (`SKILL.md:177-178`); the emit line must say "re-run" means after the last message.
- Do not add `--wave-width` to `mark.py claim`: the claim is whole, and `test_run_budgets.py:369` pins the flags as claim's budget flags alone.
- The pause is prose; only the `cooldown:` lines show a miscounting session.

## Change 2 — spec-review confirmer fan-out cap

**(i) Current text**

- `skills/spec-review/contracts/run-sequence.md:126-129`:
  > **Mode** — `auto` (default) is `fast` when scope's
  > `fast_mode_default` holds (≤ 400 added lines and ≤ 5 files), else
  > `full`. `full`: the three lens spawns, per-lens triage, cross-lens
  > pass, one independent confirmer per kept finding. `fast`: one general
  > reviewer and inline confirmation, so every finding is `unconfirmed
  > (self-checked)`. Without subagent dispatch every mode confirms inline.
- `:147-149` (Order step 5): "Triage per lens … → cross-lens … → confirm each kept finding (`run-save --stage confirm-<F-id>` each)."
- `skills/spec-review/SKILL.md:258-260` mirrors it; `:183-185`: "Then every KEPT finding is **independently confirmed** by someone who did not write it."
- **Existing cap precedent, project mode only:** `review_orchestrator.py:76` `PROJECT_CONFIRM_PARTS = 3`; `:604` `"confirm_before_spawn": len(parts) > PROJECT_CONFIRM_PARTS}`.
- **Oracle dispatch:** `:1436-1448` `STAGES` (one `confirm-<F-id>` per finding); `:1610-1632` `_next_stage`; `:1847` `BRIEF_SYSTEMS`; `:2136-2163` `_confirm_ask`; `:21` "one ask per spawn".
- **Failed-call rule:** `:44-55` — "counts these retries against a bound of three per stage", i.e. per `confirm-<F-id>`.
- No cap is stated in `panel.md`, SKILL.md or the agents. No test pins "one independent confirmer per kept finding".

**(ii) Proposed wording** (`run-sequence.md` § Mode, appended to the `full` sentence)

> Confirm in **batches of at most 5 findings**: one message per batch, one fresh
> confirmer per finding, the next batch only once the last has answered; a
> `confirm-<F-id>` stage is saved per finding as before. Above 20 kept findings,
> confirm in severity order (high, then medium) and stop at the owner's ask before
> the rest.

- Order step 5: "→ confirm each kept finding, at most 5 per message". `SKILL.md:258-260`: "(batches of ≤ 5)".
- Optional oracle change: `crosslens` gains `"confirm_batches": [[ids…], …]`. `STAGES` and `_next_stage` are unchanged.

**(iii) Pins**

- `skills/spec-review/tests/test_review_orchestrator.py:1266-1284`: the STAGES block at `run-sequence.md:27-31` must match `ro.STAGES`; do not touch it.
- `:828-844, :975` (`ask --kind batch`): untouched.
- No pin on the Mode paragraph; add one, and a test for `confirm_batches` if the oracle changes.
- No `ctx` key changes, so `ASK_CASES` holds.

**(iv) ADR — spec-review D-032: confirmation fans out at most five confirmers at a time**

> **Context**. Full mode confirmed "one independent confirmer per kept finding" with no bound. The oracle's stage names are per finding, so a review keeping dozens of findings spawned dozens of confirmers in one message, and a rate limit failed them together (D-025, three retries per stage).
> **Decision**. Confirmation runs in batches of at most 5, one message per batch, the next after the last answers; above 20 kept findings the order is severity-first and the run stops at the owner's ask. Independence is unchanged; `crosslens` prints the batch plan; `STAGES` and resume order are unchanged; `confirm_before_spawn` stays.
> **Consequences**. The widest stage is bounded at 5. The cost if wrong: more messages, and past 20 kept findings one owner ask.

**(v) Risks**

- Below 20 findings the kept order stands; say so.
- A resumed run replays `confirm-<id>` one by one; § Resume must say to batch.

## Change 3 — spec-discover researcher brief

**(i) Current text**

- `skills/spec-discover/SKILL.md:91-101`:
  > **2a — gather the evidence pack.** Before any lens spawns, collect
  > the external grounding: prior art and competing tools on GitHub
  > (stars, activity, maintenance signals) plus 2–4 authoritative web
  > sources. Format: one finding per line, at most 8 lines,
  > `<finding> — <url> (accessed <YYYY-MM-DD>)`; budget about ten
  > searches or fetches. A neutral researcher subagent gathers it where
  > the harness can spawn one, the session itself otherwise — never a
  > lens seat. …
- `contracts/run.md:41-49` (canonical) and `:128-132`: "one neutral researcher, never a lens seat".
- `SKILL.md:201-233` § Spawn mechanics covers the panelist only (`:222-225`).
- **Briefs that exist:** `skills/spec-discover/agents/panelist.md` alone.
- `panelist.md` frontmatter (`:1-18`): `name: spec-panelist`, folded `description: >-`, `model: inherit`, `tools: Read, Grep, Glob`, `disallowedTools:` Write, Edit, Agent, Task, SendMessage, NotebookEdit. Sections: `# Panelist` → `**Mission**` → `## Your lens` → `## Spine (every lens)` → `## Output` → `## Guardrails`.
- `AGENTS.md:51-55` lists archetypes per skill; discover is absent.
- **ADRs:** D-002, D-007, D-010, D-012, D-013.

**(ii) Proposed wording** (`skills/spec-discover/agents/researcher.md`)

```markdown
---
name: spec-researcher
description: >-
  Evidence agent of the spec-discover stage-2a evidence pack: finds prior art
  and competing tools on GitHub and 2–4 authoritative web sources for one
  idea, and returns the pack — at most 8 lines, one finding per line,
  `<finding> — <url> (accessed <YYYY-MM-DD>)` — and nothing else. Never a
  lens seat, never a verdict. Spawned only by the spec-discover session.
model: inherit
effort: medium
tools: Read, Grep, Glob, WebSearch, WebFetch
disallowedTools:
  - Write
  - Edit
  - Agent
  - Task
  - SendMessage
  - NotebookEdit
---
# Researcher (the stage-2a evidence pack)
**Mission**: ground one idea in what already exists. You gather; you never judge.
## How to work   (GitHub signals first, then ≤ 4 web sources; ~10 searches or fetches)
## Output        (the pack's pinned format; "no external search run — internal idea" on request)
## Guardrails
```

- `SKILL.md:96-98` → "… — the `spec-researcher` type where registered, otherwise a generic spawn leading with the `agents/researcher.md` body — the session itself otherwise; never a lens seat."
- `contracts/run.md:45-47`: same sentence.
- `AGENTS.md:51-55`: add "· discover: panelist, researcher".

**(iii) Everything the brief requires**

| # | File | Change |
|---|------|--------|
| 1 | `skills/spec-discover/agents/researcher.md` | source of truth |
| 2 | `agents/researcher.md` (repo root) | generated by `agent-defs.py --target agy`; `drift-check.py:261-290` fails until regenerated (`sync.sh` writes it) |
| 3 | flat def roots | automatic: `agent-defs.py:236-238` globs `agents/*.md`; `omp-defs.py:7-9` likewise |
| 4 | `tools/plugin-manifest.py` | no edit (`:91-101`); only a VERSION bump changes `plugin.json` |
| 5 | `tools/tests/test_parity.py:37-47` | no edit required: SHIPPED covers the graph-shipping trio only |
| 6 | `skills/spec-discover/tests/test_flow_contracts.py:87-95` | add `test_researcher_brief_is_def_generator_compatible` |
| 7 | `tools/grade.py:79-95` | auto-discovered (`:119-122`); the brief needs `**Mission**`, `## How to work`, `## Output`, `## Guardrails`, and a `digest:` token |
| 8 | `tools/tests/test_grade.py:99-107` | optional: add `"agent:spec-researcher"` |
| 9 | `tools/tests/test_sync.py:66-68` | optional: add the brief to `SYNC_CORPUS` |
| 10 | `skills/spec-discover/decisions/014-researcher-archetype.md` | the ADR |
| 11 | `CHANGELOG.md`, `VERSION` 0.2.0 → 0.3.0 | bump rule assumed, not read |
| 12 | `diagrams/spec-discover-flow.mmd:13` | optional |
| 13 | `evals/cases.md` | no case mentions the researcher; optional |

**(iv) ADR — spec-discover D-014: the stage-2a researcher is an archetype with a brief**

> **Context**. Stage 2a names "a neutral researcher subagent" with no brief, agent type or `model:` line. The session improvises the prompt each run. It is the skill's one spawn with no brief.
> **Decision**. `agents/researcher.md` (`spec-researcher`): `model: inherit`, effort `medium`, Read/Grep/Glob/WebSearch/WebFetch, no writes, no spawns. It returns the pack in the pinned format and nothing else. The session still gathers inline where it cannot spawn; independence (D-002) is untouched. No tools report or digest schema is required.
> **Consequences**. One def per dialect installs; the root persona and AGENTS.md gain `researcher`. The cost if wrong: a harness without web tools is a failed spawn, and the session falls back to inline.

**(v) Risks**

- `effort:` is documentation only unless a renderer uses it; the droid renderer's use of `fields` (`agent-defs.py:163-175`) was not traced.
- omp drops WebSearch/WebFetch (`:25-26`), so the role cannot work there; the inline fallback covers it.
- The researcher must not carry "### Refusals and failed calls" (`test_kit_rules.py:155-170`).

## Change 4 — spec-build light-form packaging

**(i) Current text**

- `skills/spec-build/contracts/delivery-pass.md:69-79`:
  > … and the
  > read-only auditor in implementation-diff mode (`--emit-spawns`
  > prepares `reviewer-diff.md` and the diff it reads,
  > `reviewer-diff.patch`, while delivery is pending). The auditor is
  > one reader: for a change touching auth, persistence, or a
  > migration — or whenever the user asks — also run `/spec-review
  > branch` and treat its confirmed findings like the auditor's. When the
  > full oracle run is out of proportion to the change, the light form is
  > the three review briefs (correctness, security, quality) spawned
  > directly on the diff, each finding verified by reading its cited
  > lines before it is reported — say in the summary that this form ran
  > and what it did not cover (no independent confirmation stage).
- **Shipped set:** `agents/developer.md`, `agents/auditor.md`, `protocol/shared-protocol.md`, pinned at `tools/tests/test_parity.py:43-44`.
- **Lens briefs** live only in `skills/spec-review/agents/`. Each cites "`panel-protocol.md` in this skill's `protocol/` dir" (`spec-review-correctness.md:33-35`), so a twin needs `protocol/panel-protocol.md` too.
- **Dedup gate:** `tools/sync.sh:723-742`. Precedent: `auditor.md` twins spec-design's, pinned at `test_parity.py:59-70`.
- `AGENTS.md:51-55`: "execute: developer, auditor".
- `reviewer-diff.patch` is written at `graph.py:1629` into the wave dir under `spawns/`; `spawns/` is deleted after C2 (`SKILL.md:350-353`).

**(ii) Options**

**(a) Byte-identical twins.**
- Files: three `agents/spec-review-*.md` copies plus `protocol/panel-protocol.md` in spec-build; `test_parity.py:37-47` SHIPPED and a twin rule covering spec-review; `AGENTS.md:51-55`; `delivery-pass.md:74-79`; CHANGELOG and VERSION 0.3.0 → 0.4.0; ADR D-077.
- Tests: `test_parity.py:50-57` and `:59-70`; `test_sync.py` (add a divergent-twin fixture); drift-check personas (root `agents/` already hold the three); `test_kit_rules.py:155-163` holds.
- Side effect: spec-build becomes the first owner of `spec-review-*.md` in flat roots. A spec-review edit not copied over makes `sync.sh` REFUSE spec-review's install (rc 4, `:739-741`).
- Risk: medium-low; same shape as `auditor.md`, with inverted ownership.

**(b) Inline, or requires spec-review installed.**
- Files: `delivery-pass.md:74-79`, plus a short § Lenses so a spec-build-only install can run it; CHANGELOG, VERSION; ADR D-077.
- Tests: none pin the sentence today; add one in `skills/spec-build/tests/test_delivery_pass.py`. No parity, sync or drift change.
- Risk: low mechanically, higher in substance. The orchestrator reviews its own diff, and a missed defect stays silent.

**(c) Route through `/spec-review` fast mode.**
- Files: `delivery-pass.md:74-79`; ADR D-077.
- Conflicts: fast mode's bounds are ≤ 400 lines and ≤ 5 files (`run-sequence.md:124-126`), and `auto` picks the mode. A spec-build-only install still cannot run it.
- Risk: high. Not recommended.

**Lean:** (a) keeps independence and matches the `auditor.md` precedent. (b) is the smallest honest change if spec-build-only installs matter more than a second reader.

**(iv) ADR — spec-build D-077 (option a): the light form's lens briefs ship in spec-build as byte-identical twins**

> **Context**. The light form spawns spec-review's three briefs, which a spec-build-only install does not ship. Each also names `protocol/panel-protocol.md`.
> **Decision**. spec-build ships the three briefs and `panel-protocol.md` as byte-identical twins, as `auditor.md` already twins spec-design's. `test_parity.py` pins the set and identity; the dedup gate refuses a divergent twin. The contract names the shipped briefs.
> **Consequences**. A spec-build-only install runs the form. A spec-review brief edit must be copied in the same change; sync-order ownership of `spec-review-*.md` passes to spec-build.

## Change 5 — fix-round step rule, and the four carrier facts

### 5a. Rounds 1–3 keep round 1's step

**(i) Current text**

- `SKILL.md:222-226`: "Continue the same developer if the harness can message a finished agent; otherwise a fresh spawn".
- `SKILL.md:228-229`: "Four rounds spawn, the fifth failure stops. Rounds 1–3 run on the brief's model."
- `SKILL.md:236-244`: round 4 "goes to a fresh developer one model step up; its payload's `Model:` line says so".
- `rules/agent-limits.md:20-21` (generated into `developer.md:254-255`): "Rounds 1–3 run on your brief's model; round 4 goes to a fresh developer one model step up".
- **Engine:** `graph.py:306` `MODEL_STEP_ROUND = 4`; `:309-310` the `Model:` line; `:1568-1573` `model_step`.
- `contracts/execution.md:5-8` defers the model-step text to SKILL.md. spec-build has no `references/` dir.
- **ADRs:** spec-build D-051, D-052, D-066; spec-design D-068, D-087.

**(ii) Proposed wording**

- `SKILL.md:228-229` → "Rounds 1–3 keep round 1's step — the brief's model — whether the developer is continued or re-spawned fresh: a re-spawn takes the brief's own `model:` line, never a step-up and never a step-down; the step-up is round 4's alone."
- `contracts/execution.md` § Fix rounds, new bullet: "**The step is the round's, not the spawn's**: a session that re-spawns rounds 2–3 on a step-up has spent round 4's escalation early — say so in the run output, and round 4 still goes one step above the brief."
- `agent-limits.md:20-21`: unchanged. `GLOSSARY.md` "model step" row: add the clause.

**(iii) Pins**

- `skills/spec-build/tests/test_execute_gates.py` and `test_mark.py` (`(3, 4, "spawn one model step up")`): unchanged.
- `tools/tests/test_kit_rules.py:84-90, 116-131`: unchanged unless `agent-limits.md` is edited.
- No test pins `SKILL.md:228-229`; no eval case describes a re-spawn on rounds 2–3.

**(iv) ADR — spec-build D-078: rounds 1–3 keep the brief's model step across a continue or a re-spawn**

> **Context**. D-051 and spec-design D-068 put the one step-up on round 4. Nothing said which step a fresh spawn on rounds 2–3 takes; a step-up re-spawn spent the escalation early.
> **Decision**. The step is the round's: rounds 1–3 run at the brief's step whether continued or re-spawned. A re-spawn at another step is a stated deviation. No engine change.
> **Consequences**. The ladder means the same thing on every resume path. The cost if wrong: an under-powered round-1 spawn waits until round 4.

### 5b. The four carrier facts

**(a) Does per-lens triage run in fast mode?**
- Open: `run-sequence.md:126-129` names no triage either way; `:147` is unconditional. `review_orchestrator.py:1621-1623` reserves `triage-general` and `crosslens` in fast mode. `panel.md:138` covers the scout only.
- Wording (§ Mode): "… , with **no triage spawn and no cross-lens pass** — the two resume slots a fast run reserves are placeholders the session skips." Plus a code comment at `:1610-1613`.
- ADR: spec-review D-033 § 1.

**(b) Who triages a fix-review finding?**
- Open: `run-sequence.md:122`; `:152-154` (step 7: verify → fix-review → next round); `panel.md:191`.
- Wording (step 7): "A fix-review finding is **not confirmed** before the next round: it enters `tracked` as `fix-review-N` with `fix: pending` (D-021) and the next round's fixer acts on it; the report labels it `unconfirmed`."
- ADR: spec-review D-033 § 2.

**(c) What the light form replaces.**
- Open: `delivery-pass.md:72-79` ("full oracle run").
- Wording: "The light form replaces the `/spec-review branch` run and **never the auditor**: the auditor's implementation-diff review always runs."
- ADR: spec-build D-079, or folded into D-077.

**(d) Which diff the lenses read.**
- Open: `delivery-pass.md:76-77` ("the diff", unnamed).
- Wording: "spawned directly on the diff — the same `reviewer-diff.patch` the auditor reads (`--emit-spawns` writes it; its absolute path leads each payload)".
- ADR: spec-build D-079.

## Design questions for the orchestrator

1. **Wave width K:** 5, or 3 (the kit's one existing fan-out number, `PROJECT_CONFIRM_PARTS`)? Should K also be stated in `rules/agent-limits.md` (then BudgetsTruthTests needs a `WAVE_WIDTH` check)?
2. **Pause length:** 1 min then 5, or the error's retry-after only? Should the term enter `GLOSSARY.md`, and should `mark.py release --reason` carry it?
3. **Researcher brief:** bare pack (lean) or a validated digest (then `digests.py`, parity closure, gains a role)? Is `effort:` a real field or dropped?
4. **Light-form option:** (a), (b) or (c); if (a), is spec-build owning `spec-review-*.md` acceptable?
5. **Confirmer cap:** K = 5? Is the "above 20 → severity-first + owner ask" rule wanted?
6. **5b(a):** confirm the intended answer before landing; the oracle's resume skeleton suggests triage does run.

## Confidence and gaps

- **High** on every quoted anchor and on the pin lists for 1a, 1b, 3 and 5a.
- **Medium** on change 2: the confirm-related oracle lines were read, but not every caller in the 3.5k-line file.
- **Not verified:**
  - `review_orchestrator.py` beyond the cited lines; `panel.md` beyond `:143-195`.
  - Whether `effort:` reaches a generated droid def (`agent-defs.py:163-175`).
  - The content of `skills/spec-review/protocol/panel-protocol.md`.
  - Whether `skills/spec-discover/tests/run.sh` enumerates test files.
  - `RELEASE.md` bump rules; a minor bump is assumed.
  - The full path `graph.py:1629` writes to.
  - No suite was run, so "pin survives" is by reading assertions.
- **Corrections to the parent's anchors:** all cited lines hold (`:862-863`, `:44-55`, `:69-79`). spec-discover has no `decisions/INDEX.md` to update.
