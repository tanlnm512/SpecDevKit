# Memo critique — Droid + GLM tier mapping and carry path

Wave 3c, 2026-12-01. Adversarial read of `/tmp/sdk-model-effort/wave2/droid-glm-memo.md`
(978 lines, nine sections, mtime 16:16 — read in full in line ranges; a sibling is
rewriting wave 2, so line numbers are as read at ~16:20). The memo's source claims
were verified by `wave3/source-verification.md` (24 confirmed, 2 partly) and are not
re-verified here except where the carry path depends on them. Read-only everywhere:
the only write is this file. No key, token or base URL was read or printed.

Labels: **[read]** = I read the line myself in this pass (repo path:line or memo
line). **[first-hand]** = the parent's observed evidence from this analysis. **[inferred]**
= my reading of stated facts; found nowhere in so many words. **[unverified]** = not
established by anything in this pass.

---

## Findings — numbered, most severe first

1. **[blocker]** · § 3 unit table (memo lines 252–262) vs § 4.1 (lines 384–403) vs
   the stated rule (lines 264–268, 368–369) · **The memo carries two incompatible
   versions of its recommended mapping (b).** The rule is "tier = the unit's effort …
   a step-up unit is always heavy" (264–268) and § 4.1 applies it by rank: all nine
   `standard / high` rows → `**heavy**` (e.g. line 384 `panelist | visionary |
   standard / high | **heavy**`; 284: "the kit's low / medium / high maps 1:1 by rank
   onto GLM's low / high / max"; 296: "the kit's three efforts fit GLM's three levels
   exactly"). But § 3's nine-unit table sends the same cell to the
   middle tier: line 259 `| standard + high | medium (5.4 @ high) — **exact** |
   medium (5.4 @ high) — **exact** |` — and line 257 sends `standard + low` to light,
   which the rule never does. The § 3 table is also inconsistent with itself about
   what "high" means: line 256 calls `economy + high → 5.4 @ max` "effort exact" while
   line 259 calls `standard + high → 5.4 @ high` "effort exact". Nine of the twenty
   spawned rows (the panelists ×3, research, plan, tasks, qa, developer rounds 1 and
   2–3) land on `max` under § 4.1 and on `high` under § 3 — the owner cannot tell
   which is recommended, and the credit and wave profiles of the two differ by almost
   everything. · **Proposed change:** decide one rule and make both tables obey it.
   My recommendation is the § 3 reading for standard units plus § 4.1's for step-ups —
   i.e. (b′) below: step-up → heavy; otherwise by effort. Then line 257 (standard +
   low → light) stands, line 256 is relabelled "effort up" (or the economy row is
   marked "not reached under the owner's posture"), and § 4.1's nine `standard / high`
   rows move from **heavy** to **medium**. If the owner instead wants the by-rank
   reading, delete the § 3 table's (b) column and say plainly that (b) means
   "max on 85 % of spawns". · Evidence: memo lines 252–262, 264–268, 284, 296,
   368–369, 384–403 [read].

2. **[should-fix]** · whole memo · **No wave-survivability analysis at all.** A grep
   of the memo for `parallel | rate-limit | concurren | 429 | surviv | per wave |
   wave of | spawns per | run budget | agent-limits` returns only incidental hits
   ("survives" 490/595, "vocabulary" 802, "surviving" 859) — nothing on the kit's
   concurrent waves [read]. Meanwhile § 4.1 puts 17 of 20 spawned rows at `max`, and
   this analysis's own agents at that configuration lost 3 of 8 concurrent spawns to
   `model_rate_limited` and one ~50-minute run to `model_provider_unavailable`
   [first-hand]. The kit's build wave is fired all at once by rule
   (`skills/spec-build/SKILL.md:157` "Spawn exactly the emitted payloads in ONE
   message — one developer each" [read]) and the review's confirm stage is one
   confirmer per kept finding (`skills/spec-review/contracts/run-sequence.md:127`
   [read]). · **Proposed change:** add the paragraph under "Wave survivability" below
   as a new § 3.1, and state in § 3's trade paragraph that (b)-by-rank is the
   configuration the failures were observed under. · Evidence: as quoted; § 9 lists
   no item for it [read].

3. **[should-fix]** · § 3 lines 295–298 · **The recommendation's decisive reason is
   refuted by its own table.** "(b) … because it makes the developer's round-4 step
   real on a plan that has no second strong model" — but § 4.1 puts rounds 1, 2–3 and
   4 all on **heavy** (lines 397–399), and § 4 says so itself: "Round 4 is heavy, and
   so are rounds 1–3" (499–501). Under (b)-by-rank the round-4 `Model:` line buys
   nothing: round 4 spawns on the same tier that just failed three times, which is
   the state the kit's own rule exists to prevent — "say so in your run output
   instead of silently taking the round on the same model" (`skills/spec-build/SKILL.md:242-244`
   [read]). The memo's own reference-file item (4) at 588–590 would then fire its
   "say so" branch on every spec. The step is only real under the *balanced* column
   (502–503) or under (b′). · **Proposed change:** drop the claim under (b)-by-rank,
   or recommend (b′), under which round 4 is one tier above rounds 1–3 by
   construction. · Evidence: memo 295–298, 397–399, 499–503, 588–590; SKILL.md:242-244 [read].

4. **[should-fix]** · § 4 lines 636–639 · **"One spec-design ADR covers it"
   undercounts by the kit's own rules.** ADRs are per skill — "Decisions are
   append-only ADRs in each skill's `decisions/` (D-###); every divergence from a doc
   contract gets its own entry rather than a silent edit (C-05)" (`AGENTS.md:65–67`
   [read]) — and each skill ships alone: "Skills are self-contained by packaging —
   each `skills/<name>/` ships alone … content used by several skills is duplicated
   on purpose and pinned by tests" (`AGENTS.md:62–64` [read]). The payload line and
   the tests that pin it are per-skill artefacts: spec-build records its own payload
   decisions (`skills/spec-build/decisions/066-…md` — "a fix-round payload states the
   rounds' arithmetic…" [read]) and its contract defers the `Model:` line to SKILL.md
   (`skills/spec-build/contracts/execution.md:7` [read]); the memo itself rewrites
   spec-build's `Gate006WaveAndFixRoundTests` (565–566). And a single
   `references/droid-modes.md` under spec-design is unreachable from the skill with
   the largest wave: spec-build, spec-ship and spec-release ship no `references/`
   directory at all (`ls -d skills/*/references` → spec-define, spec-design,
   spec-discover, spec-review only [read]), and skill-dir resolution prefers the
   running SKILL.md's own directory (`HARNESS-FACTS.md:47` [read]). · **Proposed
   change:** state the true count — one spec-design ADR (master `graph.py`, the file,
   the D-017/D-068/D-087 amendments, the glossary term) plus one ADR in each of the
   other six spawning skills for its payload contract and tests, the reference file
   duplicated into every spawning skill with a `tools/tests/test_parity.py` pin, and
   two HARNESS-FACTS rows corrected (`:36`, `:65` cite a file that does not exist).
   · Evidence: as quoted.

5. **[should-fix]** · § 4 line 471 · **The headline count does not match its own
   table, and the table double-counts one unit.** "Tiers (4.1, six skills, 21 spawned
   units): heavy 18 · medium 3 · light 0" — table 4.1 (lines 384–403) has 20 rows:
   heavy 17 · medium 3 · pending 5 (counted mechanically [read]). The auditor's
   implementation-diff mode is listed twice — line 396 under spec-design
   ("implementation-diff mode") and line 400 under spec-build ("implementation-diff
   review (the delivery pass)") — the matrix's one row "boundary: spawned by
   spec-build; scored for coupling" (`wave2/matrix.md:88` and `:110` [read]) — so
   the distinct count is 19 (heavy 16 · medium 3). The parent's brief repeats the
   wrong figure ("21 spawned units → heavy 18"). · **Proposed change:** print 19
   distinct (16 / 3 / 0 under (b)-by-rank) and footnote the shared unit. · Evidence: as quoted.

6. **[should-fix]** · § 5 lines 743–758 · **The probe's read step is not yet
   evaluable, and its effort half may be unverifiable.** (i) Step 4 reads "the model
   and effort in its header" of each subagent's session, with a fallback to "the
   session files Droid keeps under `~/.factory/`" whose "exact path is unverified in
   this pass" (929–931, § 9 item 5) — so the pass criterion depends on a location the
   memo does not have. (ii) For call 3 the only difference between "heavy routed"
   (5.4 @ max) and "fell back to inherit" (the session, 5.4 @ low) is the *effort*;
   if the record shows the model but not the effort, call 3 cannot pass or fail.
   (iii) Step 3 fires five Task calls "in **one** message" — five concurrent spawns,
   which is exactly where the first-hand evidence sits (5 of 5 survived, 3 of 8
   failed): a `model_rate_limited` on call 4 would read as a routing failure. (iv)
   Step 1 offers a scripted route (`droid exec --settings … -r low`) but Check 1
   (`/settings` → Subagents) exists only on the interactive route. · **Proposed
   change:** see "The probe" — locate the record first (step 0), run three calls
   sequentially, fold Check 1 into call 1's record, and say that effort is verified
   only if the record carries it. · Evidence: memo 716–758, 929–931; flags
   `-m, --model <id>`, `-r, --reasoning-effort <level>`, `--settings <path>` read
   off `droid exec --help` [read, Droid 1.24.0].

7. **[should-fix]** · § 3 lines 284, 296 · **The by-rank reading is an inference
   presented as a fit, and it is never priced.** "the kit's low / medium / high maps
   1:1 by rank onto GLM's low / high / max" — the matrix's ladder tops at `high`
   (`wave2/matrix.md:5` "Effort: low / medium / high" [read]); GLM's `max` is a rung
   the matrix never named. Under that reading no six-skill unit ever runs at GLM
   `high` except the three medium ones, and (b) is "today's inferred default (every
   spawn at the session's effort, probably max — memo 83–93) minus three units". The
   owner should be told that (b)-by-rank changes almost nothing from the state the
   memo opens by calling a problem (78–81), and that the price of `max` over `high`
   is "not fetched; no data" (§ 9 item 7, 938–939). · **Proposed change:** one
   sentence in the trade paragraph: "(b) by rank = today's default made explicit;
   (b′) is the only mapping that changes the tier of any standard unit." · Evidence: as quoted.

8. **[nit]** · § 4 lines 366, 530–532, 548, 610 · **Wrong line, and a scope
   overreach.** The memo (and the parent's brief) cite `HARNESS-FACTS.md:43` for "The
   kit names no harness in its prose: the picker is a conditional clause…" — that
   sentence is the consequence cell of the **structured-ask** row at
   `HARNESS-FACTS.md:39` (evidence `spec-define/decisions/019-…`,
   `spec-discover/decisions/008-…`); `:43` is the "Stages with user contact … the
   panel always runs as one wave" row, which the memo cites correctly at 416 [read].
   And the row is scoped to the ask picker, not a kit-wide rule; the kit-wide
   statements are D-035's and D-017's ("which is exactly why this does not belong in
   it", `017-…md:12–14` [read]). · Cite `:39` for the quote; cite D-017/D-035 for
   the scope. · Evidence: `HARNESS-FACTS.md:39,43`; `017-…md:1–14`.

9. **[nit]** · lines 59, 285, 311, 345–346 · `x1` and `x3` are referenced seven
   times ("x1 §4", "x3 §2.4, §8", "x3 §7") and never defined — only `x2` is
   (17–18). · Add the two paths (`wave1/x1-tooling-pinning.md`,
   `wave1/x3-evidence-and-intents.md`) to the label list. · Evidence: grep [read].

10. **[nit]** · § 4 lines 596–598, 611–612 · The pointer sentence — "where the
    harness routes spawns by a tier, its mapping is under `references/`" — names a
    directory three spawning skills do not have and no file; a Droid orchestrator in
    `/spec-build` would find nothing. · Name the file. Consider a harness-neutral
    filename (the same "(step, effort) → tier" question recurs on omp, Claude Code
    and zcode — memo § 6, 775–785), with the Droid mapping as one section; D-017 and
    `HARNESS-FACTS.md:36/:65` are amended either way. · Evidence: `ls -d skills/*/references` [read].

11. **[nit]** · lines 38–42, 553–555 · "the line needs its own term" — but the memo
    uses bare "effort" for reasoning effort throughout and proposes no term.
    `GLOSSARY.md` has `**Effort**` = effort tier (`:45`) and `model step` (`:46`) and
    nothing for reasoning effort (grep `reasoning|thinking` → no term [read]). ·
    Propose the term now — e.g. *reasoning level* (Droid's `reasoningEffort`, omp's
    "thinking-level") — and use it in the payload line (`- Reasoning level: high`),
    so the kit's two ladders never share a word. · Evidence: `GLOSSARY.md:45–46`.

12. **[nit]** · § 4 lines 557–559 · "the next free number is D-097, highest + 1
    (`INDEX.md:18` already says 'D-097 is the latest', which is stale today)" —
    correct (highest file `096-…md`; `INDEX.md:18` [read]), but spec-design has a
    second silent gap: no `094-*.md` exists (`ls` → 093, 095, 096; `git log --all --
    'skills/spec-design/decisions/094-*'` → nothing [read]) while the INDEX records
    only "D-077 was never recorded" (`INDEX.md:5`). · Whoever writes D-097 should
    record the D-094 gap in the same INDEX line. · Evidence: as quoted.

Counts: **blocker 1 · should-fix 6 · nit 5.**

---

## Wave survivability — the paragraph the memo should have

The kit's own glossary defines a wave as "one concurrent run of the whole frontier"
(`GLOSSARY.md:59`). The largest waves, in order: (1) **spec-build's ready wave** —
one developer per runnable task, and the fallback route fires all of them at once:
"Spawn exactly the emitted payloads in ONE message — one developer each"
(`skills/spec-build/SKILL.md:157`); its width is the frontier's, bounded only by the
run budget — `BUDGET_SPAWNS = 30` per run and again per spec, `BUDGET_MINUTES = 120`
per run (`skills/spec-design/scripts/specstate.py:862–863`; `HARNESS-FACTS.md:87`
names both defaults an open assumption no recorded run measures). (2) **spec-review's
confirm stage** — "one independent confirmer per kept finding"
(`skills/spec-review/contracts/run-sequence.md:127`), N = findings kept, no cap found
in this pass; ahead of it the three lens spawns in parallel (`wave1/spec-review.md:10`).
(3) **spec-discover's three panelists** — "one wave of fresh, parallel, digest-only
spawns" (`HARNESS-FACTS.md:43`). (4) **spec-design's plan ∥ tech ∥ qa** — three
spawns at `**Effort**: large`, ONE merged payload at `standard` (`024-…md:10–16`).
Under a max-everywhere mapping each of these is N concurrent glm-5.4 sessions at
`max` — the configuration under which this analysis's own agents failed: 3 of 8
concurrent heavy spawns returned `model_rate_limited`, 5 of 5 survived, and one
~50-minute heavy run died with `model_provider_unavailable` [first-hand]. The kit's
existing cushion is per spawn, not per wave: a rate-limited developer spawn "is not a
failed implementation" — release the claim, spawn again, "count the retries: three
per task, then stop" (`skills/spec-build/SKILL.md:191–197`); "A failed call is not a
round" (`run-sequence.md:45–50`); the agents' own "Wait, then retry … up to three
times, pausing between tries" (`rules/engineering-rules.md:41–45`). Each retry is a
new claim against the 30-spawn budget, so a wave failing 3 of 8 costs three retries —
a 20-task spec at that rate spends about 27 of its 30 before any fix round
[inferred from the two numbers]. **What the owner controls without a kit change:**
the three tier efforts (lower effort = fewer thinking tokens and shorter spawns;
whether that eases `model_rate_limited` is unverified — the failures are equally
consistent with a concurrency cap, which no tier setting touches); the session's own
effort; `**Effort**: standard` on spec.md, which collapses spec-design's wave to one
spawn (D-024); the headless route's `--parallel N` (default 1, `graph.py:3365`) if a
runner is ever written; and spec sizing — a frontier wider than five is where the
failures began. **What needs a kit change:** the "ONE message" rule (SKILL.md:157) →
"at most K at a time"; a cap or batching on the confirmer fan-out; and a named pause
before re-spawning a rate-limited task (SKILL.md:191–197 says release and spawn
again with no pause — the pause lives only in the agents' rule). `rules/agent-limits.md`
holds none of these numbers: it carries the developer's fix-round cap (4) and
self-check reruns (2) and the fixer's fix rounds (default 2) — the run budgets live
in `specstate.py` and in the briefs' injected `§ Budgets` section, which is a
generated surface (`rules/agent-limits.md:1–8`).

---

## Mapping evaluation

Units: six-skill spawned units = 19 distinct (20 table rows; the auditor
implementation-diff unit is shared) + 7 spec-review roles (uncalibrated, from
`wave1/spec-review.md:284–290`, quality-first column; security's and the fixer's
empty quality-first cells read `= balanced`). "At max" counts units on 5.4 @ `max`.

| mapping | units per tier (light / medium / heavy) | wave of 3–7 at max? | expressible with one `complexity` argument? | credit trade | verdict |
|---|---|---|---|---|---|
| **(b) by rank** — tier = effort by rank (high → heavy), step-up → heavy; light 5.4@low · medium 5.4@high · heavy 5.4@max (memo § 4.1 reading) | six skills 0 / 3 / 16 · with spec-review 0 / 4 / 22 | **Yes** — the build wave (N developers, rounds 1–3), the discover panel (3), the review panel (3) and the confirmer fan-out (N) are all at max; max spawns per wave = the wave | yes | every spawn at 5.4's rate; 9 six-skill + 5 review units the matrix rated `high` run at `max` — more thinking tokens (billed as output), longer spawns against the 120-minute budget, more concurrent max sessions; magnitude unmeasured (memo § 9 item 7) | the only version under which no spawn sits below today's inferred default — and the version the first-hand failures were observed under; the round-4 step is not expressed (finding 3) |
| **(b′) step-up buys max** — step-up → heavy; otherwise by effort (high or medium → medium, low → light) (memo § 3 line 259 reading, corrected) | six skills 0 / 12 / 7 (8 rows) · with spec-review 0 / 17 / 9 | **No** — max spawns per wave: design tech ∥ qa 1 (or the merged spawn 1), review panel 2, build wave 0 unless a round-4 payload rides it (≤ 1 per task at fix round 4), confirmers 0, discover panel 0 | yes — one rule, a function of the unit's (step, effort) cell | 14 units at 5.4@high instead of @max — fewer thinking tokens and shorter spawns (direction certain, magnitude unmeasured); no Flash saving exists under quality-first for any mapping; the cost is the matrix's medium/high distinction collapsing for standard units | **recommended** — the only mapping under which the kit's one escalation is visible at the spawn, and no kit wave holds more than two max sessions |
| **(a) by model step** — light Flash@high · medium 5.4@high · heavy 5.4@max (memo 235–236, 317–328) | under quality-first **identical to (b′) on every unit** — the matrix holds no `economy` row (memo 288–291; `matrix.md` quality-first column), so the Flash rung is unused (0 / 12 / 7 · 0 / 17 / 9); balanced: +1 on Flash (constitution lens, `matrix.md:81`); cost-first: developer r1 (`:107`), constitution (`:81`), scout (`wave1/spec-review.md:284`) | same as (b′) | yes | Flash ≈ ¼ of 5.4's per-token rate until 2026-12-24, ≈ ½ after (memo 243–247) — reachable only with the cost-first column; developer-on-Flash is D-016's recorded cost-if-wrong ("@smol implementers producing more fix rounds than they save", `016-…md:45`) | as a *tier table* it is the recommended block with Flash on the unused rung; the memo rejected it for a case (developer/analyst on Flash) that does not arise under the owner's posture, and never noticed it had already placed the standard row at 5.4@high |
| **(a′)** Flash only for the briefs that carry `model: sonnet` (analyst, developer) | under quality-first a **no-op** — the matrix moved all six cheap-tier seats to standard or step-up (memo 485–491): 0 units on Flash; balanced 1; cost-first 3 | same as the base mapping | yes | same as (a) | reject under quality-first: either changes nothing or re-risks exactly the coding unit the matrix promoted |

**Recommendation (≤10 lines).** Adopt (b′): step-up units → `heavy` (5.4 @ max);
every other unit by effort — `high` or `medium` → `medium` (5.4 @ high), `low` →
`light` (5.4 @ low). It is expressible with one `complexity` per spawn, it uses all
three tiers, and it is the only mapping under which developer round 4 runs one tier
above rounds 1–3 and the contract/implementation-diff auditor outranks the roles it
judges — the step D-068/D-087 exist to make real. The trade, plainly: 14 units the
matrix rated `standard / high` run at GLM `high`, not `max` (the matrix never named
`max`; the price of `max` over `high` is unmeasured — memo § 9 item 7); in exchange
the max population drops from 22 units to 9, no kit wave holds more than two max
sessions, and the build wave and the confirmer fan-out — the kit's two largest — run
at `high`. If the plan's caps are not the binding constraint and the owner wants the
by-rank reading, (b)-by-rank is safe for quality (nothing below today) but should be
chosen knowing it is the configuration that failed 3 of 8, and that it does not make
round 4 a step. Under either, write all three `*ReasoningEffort` keys (memo rule 1,
203–213). (a′) is a no-op under the owner's posture.

Units per tier under (b′): **six skills light 0 · medium 12 · heavy 7** (19 distinct;
8 heavy rows); **with spec-review light 0 · medium 17 · heavy 9** (26).

---

## Session recommendation per skill — under (b′)

Model: glm-5.4 for all seven sessions (nothing stronger exists on the plan; 5.3 is
older and costlier — memo 240–243). Reasoning effort: the matrix's step-up
orchestrator units have nothing to step to in model, so the step is spent as effort
(memo 479–482). Sources: memo table 4.2 (423–463) for six skills; `wave1/spec-review.md:279–283`
for spec-review (uncalibrated).

| skill | session model · effort | why |
|---|---|---|
| /spec-discover | glm-5.4 · **high** | orchestrator units medium ×3, low ×1, high ×2 (423–428); no step-up at session level; equals the panel's medium tier under (b′) |
| /spec-define | glm-5.4 · **max** | step-up / high on the grilling rounds and on authoring intent.md, "session-level only" †C-4 (430, 432) — the step is spent as effort |
| /spec-design | glm-5.4 · **max** | step-up / high on "draft spec.md from intent" †C-4 (435); high on contract-review orchestration and the approve gate (440–441) |
| /spec-build | glm-5.4 · **high** | every orchestrator unit is standard; high on the delivery pass (444); the step-ups are in spawns (the auditor, round 4) |
| /spec-review | glm-5.4 · **max** *if the matrix keeps wave 1's quality-first cells* — else high | wave 1 puts step-up · high on the orchestrator's triage + crosslens and on synthesis (`wave1/spec-review.md:281–282`); pending the matrix — the memo's 4.2 has no spec-review rows |
| /spec-ship | glm-5.4 · **high** | the one step-up (PR draft, "thin", medium effort) sits below high (452); the rest low/medium |
| /spec-release | glm-5.4 · **high** | same shape (458) |

The memo recommends `max` for every session (349–351, 482–484). Under (b′) that is
needed only for the two (or three) sessions with step-up orchestrator units.

**What "one global setting" implies.** (1) The session's effort is one value for the
whole session — no kit or tier table can vary it per unit (memo 482–484: 41
orchestrator units, one effort), so it is a **per-session manual choice** made when
the session for that skill starts (`-r, --reasoning-effort <level>` on `droid exec`,
or `/model` in the TUI — the exact TUI control is unverified, memo 724–727), and it
must be set before the first unit runs, because the opening units (intake, grilling,
drafting) are the step-up ones. (2) It is also the **default for every spawn that
escapes routing** — all of them while the tier keys are unset (memo 78–81), and any
custom kit droid spawned without `complexity` once `tools/sync.sh` has installed the
defs (memo hazard 1, 643–652; hazard 4, 669–676). Under (b′) with all three effort
keys written, the escape hatch is hazard 1 only; a session deliberately set to
`low` would silently lower a mis-routed spawn. (3) "Heavy reads as as good as the
orchestrator" (memo 350–351) holds only for the `max` sessions; a `/spec-discover`
session at `high` sits level with its panel, below nothing. (4) The zero-effort
alternative is to leave the session at the model default (inferred `max`, memo
83–93): every session at max, the memo's recommendation, the costliest, and safe for
quality.

---

## Carry-path verification — each claim checked

| claim (memo) | verdict | evidence |
|---|---|---|
| C-03: the harness-neutral core never calls a harness API; per-harness surface generated under `tools/` (522–525) | CONFIRMED | `AGENTS.md:15–18` "The harness-neutral core — `scripts/`, agent briefs, `protocol/`, templates — never calls a harness API or branches on which harness runs it; per-harness surface (install layout, agent-def dialects, manifests) is generated under `tools/` (C-03)." |
| `HARNESS-FACTS.md:36` "The Droid adaptation lives in `references/droid-modes.md`, not SKILL.md; model steps ride the Task call's `complexity` argument instead of a def-level model" (526–529) | CONFIRMED verbatim | `HARNESS-FACTS.md:36`, consequence column; evidence column cites `017-droid-spec-mission-modes.md`, `015` |
| `HARNESS-FACTS.md:43` "The kit names no harness in its prose: the picker is a conditional clause, keeping the one-shape-for-every-harness rule (D-035) intact" (530–532) | PARTLY — quote verbatim, **line wrong**: it is `HARNESS-FACTS.md:39`; `:43` is the "Stages with user contact … one wave of fresh, parallel, digest-only spawns" row (finding 8) | `HARNESS-FACTS.md:39` (ask-picker row), `:43` (user-contact row); D-035's "not a kit surface" at `035-one-engine-no-dialects.md:25` |
| No `skills/*/SKILL.md` contains "Droid"/"droid" (532–533) | CONFIRMED | `grep -il droid skills/*/SKILL.md` → no match |
| The only "complexity" in any SKILL.md is `spec-review/SKILL.md:148` (515–517) | CONFIRMED | grep → one hit, `skills/spec-review/SKILL.md:148` "complexity the next reader pays for" |
| The round-4 `Model:` line — `MODEL_STEP_LINE` at `graph.py:306-311`, written beside `spec_dir`/`repo`/`skill_dir` at `:1739-1745` (D-068 d1, amended by D-087 d3) (536–541) | CONFIRMED (±1 line) | `skills/spec-design/scripts/graph.py:306–311` (`MODEL_STEP_ROUND = 4`, `MODEL_STEP_LINE`); `:1739–1745` (`header.append(MODEL_STEP_LINE)` at 1745); `068-…md:16–23` d1, `:35–40` d4 "No model id, no frontier change"; `087-…md:33–38` d3 "amends D-068 decision 1's line" |
| `{model}` takes `<model>+1` on that round (`:1579-1586`; D-087 d1) (539–541) | CONFIRMED | `graph.py:1579` `MODEL_STEP_SUFFIX = "+1"`, `:1582–1586` `payload_model`; `087-…md:15–21` d1 |
| D-024: `**Effort**: tiny \| standard \| large` is the agent-count tier (39–41, 553–555) | CONFIRMED — and it is a **wave-size** knob | `024-mechanical-effort-tier.md:1` "spec.md's `**Effort**:` field collapses the design waves at `standard`"; `:10–16` — at `standard` the plan ∥ tech ∥ qa wave becomes ONE merged designer payload; `GLOSSARY.md:45` "`**Effort**` header's value is the *effort tier*, and a model's strength is a model step" |
| `references/droid-modes.md` does not exist; deleted in `1949401` as `skills/spec-to-prod/references/droid-modes.md`, never at the spec-design path; `mission-brief.md` equally absent; three citations the only hits (576–579, 842–850) | CONFIRMED | `ls skills/spec-design/references/` → `constitution.md`, `sizing.md`; `git show --stat=220 --format= 1949401` → `skills/spec-to-prod/references/droid-modes.md \| 101 -----`, `…/mission-brief.md \| 54 ---`; `git ls-files \| grep droid-modes` → nothing; `git log --diff-filter=D -- '*droid-modes.md'` → `1949401` only; grep → `HARNESS-FACTS.md:36`, `:65`, `017-…md:16` only |
| D-017's mapping sentence `017-…md:21-23` "the D-016 cheap tier maps to `light`" (286, 858–860) | CONFIRMED verbatim | `017-droid-spec-mission-modes.md:21–23` "Task `complexity` mirrors the briefs' `model:` frontmatter (the D-016 cheap tier maps to `light`), keeping the tiering signal single-sourced." |
| D-017 wanted "SKILL.md carries only a pointer section" (594–595) | CONFIRMED | `017-…md:16–18`; and `:12–14` "Every other harness runs the SKILL.md playbook unchanged, which is exactly why this does not belong in it" |
| `render_droid` forces `model: inherit`; `effort` parsed and never rendered (`tools/agent-defs.py:139`, `:169`) (61–66, 619–620) | CONFIRMED | `tools/agent-defs.py:139` `if key in ("model", "tools", "effort"):`; `:163–173` `render_droid` — `fm = […, "model: inherit"]` at 169, no effort key emitted |
| D-015 "Droid defs never pin models" (620–621) | CONFIRMED | `015-harness-support-model.md:17–19` "Droid defs never pin … tiers already ride the Task call's `complexity` argument." |
| D-016's cost-if-worth "`@smol` implementers producing more fix rounds than they save" (285) | CONFIRMED | `016-round-one-cheap-tier.md:45` "**Cost if wrong**: @smol implementers producing more fix rounds than" |
| D-036 records the one-archetype trade, not a prohibition (495–498) | CONFIRMED | `036-five-archetypes-lens-payloads.md:21–23` "task-breaker's cheap tier folds into designer (inherit) — the price of one-archetype-per-doc" |
| spec-build SKILL.md § Fix rounds: name the step, resolve by harness, "say so" when nothing is stronger (97–101, 600–603) | CONFIRMED | `skills/spec-build/SKILL.md:238–244`; the "say so" sentence at 242–244 |
| Fallback spawn: "the payload embeds the brief body; spawn it on a general-purpose agent" (54–55) | CONFIRMED | `skills/spec-build/SKILL.md:328–330` |
| The model-id guard is the rubric's, `sonnet` exempt (363–364) | CONFIRMED | `tools/grade.py:70–77` `HARDCODED_MODEL` = `opus|haiku|gpt-*|glm-*|gemini-*|claude-*`; `sonnet` absent |
| Next free spec-design D-number is D-097; `INDEX.md:18` says "D-097 is the latest" (557–559) | CONFIRMED (+ a second gap, finding 12) | highest file `096-…md`; `INDEX.md:18` "New decisions continue from the highest number (D-097 is the latest)."; no `094-*.md` in the tree or history |
| Run budgets: 30 spawns per run and per spec, 120 minutes per run | CONFIRMED — not in `rules/agent-limits.md` | `skills/spec-design/scripts/specstate.py:862–863` (`BUDGET_SPAWNS = 30`, `BUDGET_MINUTES = 120`; "Tokens are not a budget: no harness reports them to the kit", 858–859); `rules/agent-limits.md:16–38` holds fix rounds (4) and self-check reruns (2) only |
| `droid exec` takes `--settings <path>` and `-r, --reasoning-effort <level>` (716–720) | CONFIRMED | `droid exec --help` [read, Droid 1.24.0]: `-m, --model <id>`, `-r, --reasoning-effort <level>`, `--settings <path>` "Path to runtime settings file merged for this process only" |
| "No test pins the `references/` directory's contents" (597–598) | NOT RE-READ | outside this pass's ≥6; the verifier's table does not list it — treat as the memo's own [local] claim |

**Is the recommended combination convention-fitting?** (i) The harness-neutral
payload line fits C-03 (written by `graph.py`, names no harness, model id or
argument), D-068 d4 and D-087 d1 (the step stays relative), and extends D-035's "not
a kit surface" exactly as D-068/D-087 already did — the ADR must say so, as the memo
notes (555–557). (ii) The recreated reference file fits D-017's Decision verbatim
("the adaptation lives in `references/droid-modes.md`") and is documentation, not a
script branch; its name names the harness, which is what D-017 decided a
`references/` file is for. (iii) The SKILL.md sentence fits only as a pointer —
D-017:18 "SKILL.md carries only a pointer section" and the spec-build § Fix rounds
precedent ("Honor that line by harness", SKILL.md:238–239) — never as the carrier.
(iv) No def carrier is correct by D-015 and by `render_droid`. **Yes, fitting — but
it needs more than one ADR** (finding 4): one spec-design ADR plus one per other
spawning skill, the file in every spawning skill with a parity pin, and two
HARNESS-FACTS rows corrected. Under (b′) the ADR amending D-017's mapping sentence
must state the whole rule — step-up → heavy regardless of effort; otherwise by
effort — because under (b)-by-rank the sentence "the D-016 cheap tier maps to
`light`" is not merely diverged from but moot: no cheap-tier unit exists under the
quality-first column (memo 485–491), so under either posture a `sonnet` brief would
route to 5.4 — the safe direction, and worth one sentence.

---

## The probe — minimal concrete version

Sound in principle: it reads the model off the harness's record and rejects
self-report, which is the kit's convention verbatim (`HARNESS-FACTS.md:70, :71, :78,
:85` "read the model that answered off the session's own usage or model record,
never the agent's self-report"). Runnable today for the two tiers the table uses —
no six-skill unit is light under (b), (b′) or (a) (memo 763–764). Changes: locate
the record first; three calls, sequentially; fold Check 1 into the first call; say
what effort verification depends on.

**Step 0 — find the record (before anything else).** From a scratch directory, run
one trivial `worker` spawn and find where Droid wrote it: the subagent card in the
TUI, or the file under `~/.factory/` whose name or contents carry the returned
`session_id`. If neither shows a model *and* an effort, the probe cannot verify
effort and step 2 below degrades to model-only — stop and say so.

**Probe file** `/tmp/sdk-model-effort/probe-settings.json` (scratch; the marker is
glm-5.3, a model the owner never runs in earnest):

```json
{
  "subagentModelSettings": {
    "lightModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "lightReasoningEffort": "low",
    "mediumModel": "custom:GLM-5.3-[GLM-Coding-Plan-Global]---Openai-0",
    "mediumReasoningEffort": "high",
    "heavyModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "heavyReasoningEffort": "max"
  }
}
```

**Step 1 — session on a config no tier has.** `droid exec --settings
/tmp/sdk-model-effort/probe-settings.json -m custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0
-r low '<prompt>'` (flags [read]; whether `-m` accepts the `custom:` id is the same
inference the memo marks — if it refuses, start the TUI, pick glm-5.4 in `/model`,
effort `low`). Prompt: "Using the Task tool only, make exactly three `worker` calls,
one at a time, waiting for each result before the next, each with the prompt
`Reply with exactly the word OK. Do not call any tool.`: call 1 with `complexity`
`medium`; call 2 with `complexity` `heavy`; call 3 with **no** `complexity` argument.
Then print the three `session_id` values and nothing else."

**Step 2 — read the record, not the reply.**

| call | `complexity` | expected on the record | proves |
|---|---|---|---|
| 1 | `medium` | glm-5.3 at `high` | the `custom:` id is accepted (Check 1) and the medium tier routes — model alone settles it |
| 2 | `heavy` | glm-5.4 at `max` | the heavy tier routes — **only if the record carries effort**; on model alone it is indistinguishable from inherit (the session is 5.4 @ low) |
| 3 | omitted | glm-5.3 at `high` | the `worker` default is medium, not the session; if it shows 5.4 @ low, read the call's arguments in the session transcript — the orchestrator may have added a `complexity` |

Pass = calls 1 and 3 show 5.3, call 2 shows 5.4 @ max. Dropped from the memo's
five: the Flash call (no unit is light under the owner's posture; add it only when
cost-first is wanted) and the `explorer` call (tests a rule the kit's fallback route
does not use unless the owner adopts "read-only roles spawn as `explorer` with an
explicit `complexity`", memo 586–587 — then add it back as call 4). Sequential, not
five-in-one-message: the first-hand evidence puts five concurrent at the edge, and a
`model_rate_limited` inside the probe would read as a routing failure.

**Step 3 — in the kit, after the real block is saved.** One real spawn per tier the
table uses under (b′): `medium` — a spec-discover panelist payload (or a spec-build
round-1 developer payload); `heavy` — a spec-design architect tech-lens payload.
Read each off the record the same way; copy the resolved model into the eval
result's free text (no carrier field exists — memo 764–766; `HARNESS-FACTS.md:85`).
Then delete the probe file; the persistent settings were never touched.

---

## Verified OK — what I checked and found sound

- Today's state (memo § 1): the brief's `model:` line reaches no Droid spawn —
  `render_droid` writes `model: inherit` unconditionally and emits no effort
  (`tools/agent-defs.py:139`, `:163–173`); no kit droid def is installed and the
  skills sit on the compat root (memo [local]; `HARNESS-FACTS.md:24`); every kit
  SKILL.md is harness-neutral (grep: no "droid"; the one "complexity" is unrelated
  prose). The [inferred] label on "the session most likely runs at max" is right.
- The lever (memo § 2): the three-rule application note is correct and the first
  rule is the one that matters under (b′) as much as under (b) — all three tiers
  share the session's model, so omitting the `*ReasoningEffort` keys collapses every
  tier to the session's effort (203–213, 661–668). "Never write `medium` as an
  effort value on GLM" (214–220) is honoured by (b′), whose medium tier is 5.4 @
  `high`.
- glm-5.3's exclusion (240–243) and the Flash promo window (243–247): taken as the
  verifier confirmed them; both mappings here keep 5.3 out.
- The 4.2 orchestrator table has 41 rows as stated (423–463, counted) and its
  point that a session cannot step per unit is correct; only its "max for every
  session" conclusion is narrower than needed (see Session recommendation).
- Candidate (4) — no droid-def carrier — is right by D-015 and by the field table
  the memo quotes; `DroidDefsTests::test_names_valid_and_model_inherits` should stay.
- Hazard 2 (read-only is not light) and hazard 5 (Spec Mode blocks write-capable
  spawns) are correct and matter more under (b′): a lens spawned as `explorer`
  without `complexity` lands on light = 5.4 @ low, the one rung the kit never chose
  for a judgment role.
- The kit already treats a rate-limited spawn as "not a failed implementation" and
  "not a round" (`skills/spec-build/SKILL.md:191–197`, `run-sequence.md:45–50`,
  `rules/engineering-rules.md:41–45`) — so the first-hand failures would not have
  burned fix rounds; they cost retries against the 30-spawn budget and wall-clock
  against the 120-minute one. The memo does not say this; it is the one wave fact
  that is already in the kit's favour.
