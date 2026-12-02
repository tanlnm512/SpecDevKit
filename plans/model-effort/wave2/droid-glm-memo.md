# Droid + GLM feasibility memo — making the per-task model/effort matrix real on the owner's harness

Wave 2b′′ (the memo critique's rulings applied), written 2026-12-01 for the
owner of `/Users/lnmtan/Projects/others/SpecDevKit` (kit at `66610a0`, main,
clean). Analysis only: nothing in the kit, nothing in `~/.factory/settings.json`,
nothing anywhere under `$HOME` was changed. This file is the only write. No key,
token or base URL was read or printed. This revision applies the orchestrator's
rulings M-1 … M-9 on the memo critique
(`/tmp/sdk-model-effort/wave3/memo-critique.md`, wave 3c — 1 blocker, 6
should-fix, 5 nits) so that the memo carries **one** recommended mapping —
**(b′), "a step up buys max"** — with the former recommendation (b) "by rank"
and (a) "by model step" kept only as alternatives with their trades stated.
Table 4.1's six skills are read from the matrix as regenerated at 17:00
(`/tmp/sdk-model-effort/wave2/matrix.md`; every count in § 4 was taken
mechanically from that file, and its cells are identical to the 16:44
regeneration this revision first read — the sibling's last rewrite moved only
the architect's tech lens and merged spawn from step-up to standard / high,
ruling †R-5); spec-review's seven roles come from wave 1's report
(`/tmp/sdk-model-effort/wave1/spec-review.md` § 3) under the orchestrator's
rulings, which the matrix's rulings †R-10 … †R-13 carry; the seven census-gap
units come from wave 2d (`/tmp/sdk-model-effort/wave3/census-gaps.md`, which
appeared while this revision was being written — scored, not yet in the
matrix). It inherits the source verifier's corrections
(`/tmp/sdk-model-effort/wave3/source-verification.md`, wave 3b).

**Labels used on every consequential claim**

- **[stated]** — in the official docs at the URL given. Unless marked
  "x2-stated", the Wave 2b author re-fetched that page (2026-12-01) and read the
  sentence; nothing was re-fetched in 2b′′.
- **[local]** — read on this machine (keys and model IDs only).
  "[local, read 2b′′]" = re-read by this revision, the line number cited as read
  then.
- **[x2 local]** — read on this machine by the Wave 1 harness researcher
  (`/tmp/sdk-model-effort/wave1/x2-harness-research.md`).
- **[x1 §n]** / **[x3 §n]** — a section of the Wave 1 tooling-pinning report
  (`/tmp/sdk-model-effort/wave1/x1-tooling-pinning.md`) / of the Wave 1
  evidence-and-intents report
  (`/tmp/sdk-model-effort/wave1/x3-evidence-and-intents.md`).
- **[local, confirmed]** — read on this machine by x2 and read again, byte-exact,
  by the source verifier (`droid exec --help`, Droid 1.24.0, 2026-12-01).
- **[verifier #n]** — row n of the source verifier's table
  (`/tmp/sdk-model-effort/wave3/source-verification.md`); it re-read the repo
  file or the live page on 2026-12-01.
- **[critic]** — a finding of the memo critique (`wave3/memo-critique.md`);
  where this memo cites a repo line for one, I re-read the line in 2b′′.
- **[first-hand]** — the orchestrator's observed evidence from this analysis's
  own agent runs on the owner's plan (§ 3.1); not re-run here.
- **[inferred]** — a reading of two or more stated facts; found nowhere in so
  many words.
- **[unverified]** — not established by anything in this pass; every item is
  listed in § 9.

Factory's documentation moved: every Factory page is cited at its live
`docs.factory.com` path (index `https://docs.factory.com/llms.txt`; the
`docs.factory.ai/llms.txt` index now serves the `docs.factory.com` index),
fetched 2026-12-01. The BYOK page is cited at the path wave 1 found it; the
verifier did not re-fetch that page.

Vocabulary (binding): a **model step** is `economy` (the cheap tier; in a brief
`model: sonnet`, on omp `@smol`) · `standard` (= `inherit`, the session's
model) · `step-up` (one model step up, the kit's `<model>+1`). The word
"frontier" is never used for a model step (`GLOSSARY.md:58` reserves it for
the ready-and-not-done graph nodes [local, read 2b′′]); the matrix's tables
print `frontier` inside two verbatim row labels only in that GLOSSARY sense.
**Effort** in this memo always means *reasoning effort* — low / medium / high,
the ladder the matrix scores — never the kit's `**Effort**` header
(`**Effort**: tiny | standard | large` on spec.md), which is the *agent-count
tier* of spec-design D-024 (`GLOSSARY.md:45` "`**Effort**` header's value is
the *effort tier*, and a model's strength is a model step" [local, read
2b′′]). The kit has no word for reasoning effort today (`grep -i
'reasoning|thinking' GLOSSARY.md` → no hit [local, read 2b′′]); § 4 proposes
one — **reasoning level** — for the payload line and the glossary, so the kit's
two ladders never share a word.

---

## 1. Today's state on the owner's Droid — what actually runs for a kit role

**What a kit role is on this machine.** No kit droid defs are installed:
`~/.factory/droids` is absent [local]. The seven skills sit on `~/.agents/skills/`
[local], the compatibility root Droid reads for skills (HARNESS-FACTS.md, "One
skill copy per machine"). So every role runs through the kit's **fallback spawn**:
the orchestrator session issues a Task tool call itself, with a built-in droid as
the `subagent_type` and the payload (brief body embedded) as the `prompt`
(`skills/spec-build/SKILL.md:328-330` "No registered agents: the default. The
payload embeds the brief body; spawn it on a general-purpose agent";
`skills/spec-design/SKILL.md:219-220`; `skills/spec-discover/SKILL.md:222-225`;
`skills/spec-ship/SKILL.md:159-163`) [local]. The kit's scripts never issue the
Task call; `graph.py`, `mark.py` and `review_orchestrator.py` read a brief's
`model:` only to copy it into the run ledger (x1 §4).

**The brief's model line never reaches the spawn.** The fallback spawn strips the
frontmatter (spec-design D-007), and even an installed droid def would carry
`model: inherit`, because `render_droid` writes that unconditionally and never
renders `effort` (`/Users/lnmtan/Projects/others/SpecDevKit/tools/agent-defs.py:139`,
`:169`) [local]. So `model: sonnet` on the analyst and the developer is inert on
Droid, and so is the kit's "no archetype carries `effort:`" state.

**What the harness does with the spawn.** `~/.factory/settings.json` has no
`subagentModelSettings` key and no top-level `model` or `reasoningEffort`; its
top-level keys are exactly `customModels`, `hasSeenMissionOnboarding`,
`logoAnimation`, `trustedFolders`; `~/.factory/settings.local.json` is absent
[local]. The three `*Model` keys therefore sit at their default `inherit`, and
the three `*ReasoningEffort` keys at "Parent/model default" [stated, fetched
2026-12-01: https://docs.factory.com/droid-cli/settings.md, § Subagent model
settings]; and "`inherit` (the default) means the subagent uses the spawning
session's active model and reasoning effort" [stated, same page].

**The consequence, stated plainly: every kit role — analyst, developer, architect,
tester, auditor, panelist, every review lens, the fixer, integrator, release-manager
— runs on the session's model at the session's effort. One model, one effort, for
every role and every lens. `complexity` changes nothing today.**

Which model and effort that is: the session model is glm-5.4 (given). Its effort
is not set in the file [local], so it is the model's default; by the BYOK rule
"When `model` or `baseModelId` matches a built-in model, that model's levels and
default apply instead" [stated: https://docs.factory.ai/docs/model-independence/byok,
as wave 1 fetched it — not re-fetched by the verifier] and the built-in row
`glm-5.3` → `low`, `high`, `max` (default `max`) [local, confirmed: `droid exec
--help` "Model details", 2026-12-01; the models page the first draft cited was
not re-fetched], applied to the owner's glm-5.4 entry (`baseModelId: glm-5.3`
[local]). **GLM-5.4's own effort set is inferred** — no Zhipu page and no Droid
catalog row names it — and so is the conclusion: the session most likely runs at
**max** [inferred].

Two side effects of that state:

- The kit's only step-up — developer round 4's `<model>+1` — has nothing to step
  to: the session is already on the plan's strongest model at its deepest effort.
  The kit's own instruction for that case is to say so: "Where the harness offers
  no stronger model … say so in your run output instead of silently taking the
  round on the same model" (`skills/spec-build/SKILL.md:242-244`) [local].
- The fallback spawn is a `worker` with "All tools" [stated, fetched 2026-12-01:
  https://docs.factory.com/harness/subagents.md, § Built-in droids], so a
  kit read-only role (auditor, the review lenses, confirmer, verifier, scout,
  panelist, integrator, release-manager — all `tools: Read, Grep, Glob` [local]) is
  read-only by the brief's prose alone, not by the harness. The read-only built-in,
  `explorer`, exists but defaults to the `light` tier [stated, same page].

| Claim about today | Label | Where |
|---|---|---|
| Task takes `complexity` = `light` \| `medium` \| `heavy`; no `model` or `effort` argument exists | stated | subagents.md, Task tool arguments (fetched 2026-12-01) |
| The three `*Model` keys default to `inherit` = the spawning session's model and effort; the three `*ReasoningEffort` keys default to "Parent/model default" | stated | settings.md, § Subagent model settings (fetched 2026-12-01) |
| The owner's file carries no routing keys and no session model/effort | local | keys of `~/.factory/settings.json` |
| `~/.factory/droids` absent; the 7 skills on `~/.agents/skills/`; Droid 1.24.0 | local | `ls`, `droid --version` |
| `render_droid` forces `model: inherit`; `effort` is parsed and never rendered | local | `tools/agent-defs.py:139`, `:169` |
| GLM-5.4's effort set is `low` / `high` / `max`, default `max` | **inferred** — glm-5.3's set is confirmed; glm-5.4's is borrowed through `baseModelId` | BYOK rule + the built-in `glm-5.3` row + the entry's `baseModelId` |
| Every kit role today runs glm-5.4 at max | inferred (follows from the rows above) | — |
| The three `custom:` IDs are byte-exact what `droid exec --help` lists | **local, confirmed** | `droid exec --help` "Custom Models", 2026-12-01 (x2 and the verifier agree) |
| Those IDs are *derived* from the display names (`custom:` + name with spaces → `-`, then `-0`) | inferred — no entry carries an `id`; "If you omit `id`, Droid derives it from `displayName`" (BYOK, as wave 1 fetched it) + the observed shape | — |

---

## 2. The lever: Droid's tier routing

**Shape and keys, quoted** [stated, fetched 2026-12-01 —
https://docs.factory.com/droid-cli/settings.md, § Subagent model settings]:

> "Subagents are routed by a complexity tier (`light`, `medium`, `heavy`). Each
> tier can pin its own model and reasoning effort under `subagentModelSettings`."

| Setting | Options (quoted) | Default | Docs' own example |
|---|---|---|---|
| `subagentModelSettings.lightModel` | "Any available model ID or `inherit`" | `inherit` | "the built-in `explorer`" |
| `subagentModelSettings.lightReasoningEffort` | "Model-dependent: `none`, `dynamic`, `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`" | Parent/model default | — |
| `subagentModelSettings.mediumModel` | same | `inherit` | "the built-in `worker`" |
| `subagentModelSettings.mediumReasoningEffort` | same | Parent/model default | — |
| `subagentModelSettings.heavyModel` | same | `inherit` | — |
| `subagentModelSettings.heavyReasoningEffort` | same | Parent/model default | — |

**The rules that decide what a spawn gets, quoted** [stated, same page]:

- "The built-in `worker` subagent runs at `medium` complexity and `explorer` at
  `light`. Custom droids and the Task tool can request a specific tier."
- "`inherit` (the default) means the subagent uses the spawning session's active
  model and reasoning effort. Upgrading the parent session's model does not
  retroactively change a tier pinned to a specific model."
- "A custom droid with an explicit `model` in its configuration uses that model
  directly and bypasses complexity routing."
- "Without an explicit reasoning effort, a routed tier preserves the parent's
  active effort when it uses the same model; if it switches models, it uses the
  routed model's default. Explicit efforts are clamped to what the selected model
  supports."

And from the subagents page [stated, fetched 2026-12-01 —
https://docs.factory.com/harness/subagents.md, § Model selection]: the
resolution order is (1) a `model` pinned in the droid's frontmatter wins; (2) when
the droid's model is `inherit` and the parent passes `complexity`, the tier maps
through the table above; (3) "Parent fallback: if no explicit routing applies, the
subagent uses the parent session's active model and reasoning effort"; (4) an
unavailable pin goes to `modelFallbacks`, else "Task returns an error without
starting the subagent". And: "The built-in `worker` and `explorer` droids use
`model: inherit`, so they follow complexity-to-model routing based on their
default tier (`medium` and `light`) unless the parent overrides `complexity`."

**Where the block may live** [stated, settings.md § Local overrides, fetched
2026-12-01]:
`~/.factory/settings.json`; or a `settings.local.json` beside it —
`~/.factory/settings.local.json` (user) or `<project>/.factory/settings.local.json`
(project) — because "Local overrides merge on top of the corresponding
`settings.json`"; or a per-process file through `droid exec --settings <path>` [x2
local, `droid exec --help`]. Whether a project-level local file is honoured for
`subagentModelSettings` specifically is not shown [unverified].

**The model IDs** [local, confirmed — `droid exec --help` "Custom Models", Droid
1.24.0, read 2026-12-01 by x2 and again, byte-exact, by the verifier] — the exact
`custom:` IDs, and nothing else (no key, token or URL field belongs in this block).
That they are *derived* from the display names is inferred (the § 1 table):
`custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0`,
`custom:GLM-5.3-[GLM-Coding-Plan-Global]---Openai-0`,
`custom:GLM-5.3-Flash-[GLM-Coding-Plan-Global]---Openai-0`.

> **The owner applies this themselves; this pass changes no settings.**
> The block is a top-level key inside the settings JSON object — merge it beside
> the existing keys; do not replace the file.

**Ready to paste — the recommended mapping (b′) of § 3:**

```json
{
  "subagentModelSettings": {
    "lightModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "lightReasoningEffort": "low",
    "mediumModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "mediumReasoningEffort": "high",
    "heavyModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "heavyReasoningEffort": "max"
  }
}
```

One thing to see plainly: **this block is the same under (b′) and under the
by-rank alternative (b).** Both name light = 5.4 @ low · medium = 5.4 @ high ·
heavy = 5.4 @ max. The two mappings differ only in *which units the kit sends to
which tier* — the `complexity` on each spawn (§ 4's carry path) — not in the
settings. Only alternative (a) changes the block (its light tier is Flash — § 3).

Three rules when applying it:

1. **Write the three `*ReasoningEffort` values even though they look optional.**
   Precisely: `inherit` is the default of the three `*Model` keys only; the three
   `*ReasoningEffort` keys default to "Parent/model default" [stated], and
   "Without an explicit reasoning effort, a routed tier preserves the parent's
   active effort when it uses the same model" [stated]. Under (b′) and (b) all
   three tiers name glm-5.4 — the session's own model — so with the effort keys
   omitted every tier takes the session's effort (probably `max`): the models are
   pinned, the efforts collapse, and the table still looks configured [inferred
   from the two stated rules]. Under (a) only the light tier escapes, because it
   switches models ("if it switches models, it uses the routed model's default"
   [stated] — `high` for Flash in Droid's catalog [local]).
2. **Never write `medium` as an effort value on GLM.** The levels are `low`, `high`,
   `max` for glm-5.3 [stated: https://docs.z.ai/guides/llm/glm-5.3, fetched
   2026-12-01; and `droid exec --help`, local] and for glm-5.3-flash [local,
   Droid's catalog only — no Zhipu page was read]; glm-5.4's set is **inferred**
   through `baseModelId: glm-5.3` (§ 1). "Explicit efforts are clamped to what the
   selected model supports" [stated: settings.md] and the clamp target for
   `medium` is not documented [unverified]. (b′) honours this by construction:
   its medium tier is 5.4 @ `high`.
3. **Undo is one value:** `"inherit"` on any tier key returns that tier to today's
   behaviour.

That the `custom:` IDs are accepted in the tier table is **inferred** (the docs say
only "Any available model ID"), which is exactly what the probe in § 5 settles.
The session's own effort — one value per session, set per skill — is § 4.3.

---

## 3. Mapping the kit ladder onto three tiers

The matrix has 3 model steps × 3 efforts = 9 units. The Task call carries **one**
argument — `complexity`, with three values — so the mapping compresses 9 units
into 3 tiers.

GLM-5.3 is in no tier: on the plan it costs **more** than 5.4 (credit multiplier
input 6.9 vs 4.6, output 24 vs 16, cached 1.7 vs 1.1 — standard rates; x2
appendix, https://docs.z.ai/devpack/overview, re-fetched 2026-12-01) and is the
older model, so it is dominated on both axes. Flash's per-token cost is about a
**quarter** of 5.4's only until **2026-12-24**: its 1.15 / 0.28 / 4 are promo rates
("From November 24 to December 24, all usage of GLM-5.3-Flash will be charged at
50% of the original quota consumption rate" [stated, same page]); the standard
rates are 2.3 / 0.56 / 8, about **half** of 5.4's [stated, same table].

### 3.0 The recommendation — (b′), "a step up buys max"

| Tier | Configuration | Which units go there |
|---|---|---|
| light | glm-5.4 @ `low` | effort `low`, and not step-up |
| medium | glm-5.4 @ `high` | effort `high` or `medium`, and not step-up |
| heavy | glm-5.4 @ `max` | **every step-up unit, whatever its effort** |

**The tier rule, in one sentence: a `step-up` unit → heavy regardless of effort;
every other unit by effort — `high` or `medium` → medium, `low` → light.** It is a
pure function of the unit's (step, effort) cell, so one `complexity` per spawn
expresses it, and nothing about the session or the other spawns changes the
answer. Two things make it the recommendation:

1. **It is the only mapping under which the kit's one escalation is visible at the
   spawn.** A step-up unit runs one tier above a `standard / high` unit: heavy
   (5.4 @ max) over medium (5.4 @ high). Developer round 4 is therefore one tier
   above rounds 1–3 by construction, and the contract / implementation-diff
   auditor outranks the roles it judges — the step spec-design D-068 / D-087 exist
   to make real. Under by-rank (b) both sit on heavy and the step is not
   expressed; the kit's own rule then says so on every spec ("say so in your run
   output instead of silently taking the round on the same model",
   `skills/spec-build/SKILL.md:242-244` [local, read 2b′′]).
2. **Under the owner's quality-first posture it never puts a unit below the effort
   the matrix asked for.** `medium` effort is rounded *up* to GLM's `high` (GLM has
   no `medium` level — § 2, rule 2); nothing is rounded down; no kit role is ever
   moved to a weaker model.

**Where each of the 9 units lands under (b′).**

| Unit | (b′) tier | What is honoured, what is rounded |
|---|---|---|
| economy + low | light (5.4 @ low) | effort exact; model rounded up — no economy model is used |
| economy + medium | medium (5.4 @ high) | effort rounded up (GLM has no `medium`); model rounded up |
| economy + high | medium (5.4 @ high) | effort exact; model rounded up |
| standard + low | light (5.4 @ low) | exact |
| standard + medium | medium (5.4 @ high) | effort rounded up (GLM has no `medium`) |
| standard + high | medium (5.4 @ high) | exact |
| step-up + low | heavy (5.4 @ max) | the step buys the top tier; effort rounded up |
| step-up + medium | heavy (5.4 @ max) | the step buys the top tier; effort rounded up |
| step-up + high | heavy (5.4 @ max) | effort exact; the model step itself cannot be honoured — no model above 5.4 exists on the plan — so it is spent as effort |

Of the 33 scored units (§ 4 — 26 from the matrix and wave 1, 7 from the census
gaps), none is light: no scored spawn has effort `low`, and the only `economy`
cell is the spec-review scout if the matrix's ruling †R-12 stands
(`economy / medium` → medium either way); none of the seven census-gap units is
economy at the recommended posture (`census-gaps.md`, summary: "none is economy
at the recommended posture"). The economy row is otherwise unreached under the
owner's posture.

### 3.0.1 The two alternatives, kept with their trades

- **(b) by rank** — the same three configurations (light 5.4 @ low · medium 5.4 @
  high · heavy 5.4 @ max), but the tier follows the effort *by rank*: low → light,
  medium → medium, high → heavy; step-up → heavy. Its reading "the kit's low /
  medium / high maps 1:1 by rank onto GLM's low / high / max" is an inference, not
  a fit: the matrix's ladder tops at `high` (`matrix.md` header "Effort: low /
  medium / high") and GLM's `max` is a rung the matrix never named. **What it
  costs:** every `standard / high` unit — 15 of the 33 — runs at `max`: more
  thinking tokens (billed as output), longer spawns against the 120-minute run
  budget, and every kit wave at max width (§ 3.1); the price of `max` over `high`
  is unmeasured (§ 9 item 7). **What it is:** today's inferred default (every
  spawn at the session's effort, probably `max` — § 1) made explicit, minus the
  five medium-effort units — the configuration under which this analysis's own
  agents lost 3 of 8 concurrent spawns (§ 3.1). It does not make round 4 a step
  (above). Safe for quality — nothing runs below today — and priced in credits
  and wave width.
- **(a) by model step** — light = economy on glm-5.3-flash @ `high`, medium =
  standard on 5.4 @ `high`, heavy = step-up on 5.4 @ `max`; the tier is the
  matrix's row. Under quality-first it is **identical to (b′) on every unit whose
  step is `standard` or `step-up`** — it differs only where a unit stays
  `economy`: that unit runs on Flash under (a) and on 5.4 @ high under (b′).
  Today that is the spec-review scout only if ruling †R-12 stands (wave 1's own
  quality-first cell for the scout is `standard / medium`, under which (a) and
  (b′) agree); none of the seven census-gap units is economy. Flash's
  rate is about a quarter of 5.4's until 2026-12-24 and about half after — the
  only per-token saving any mapping can reach — and it reaches it by putting a
  kit role on the small model, which the kit's own spec-design D-016 names as its
  cost-if-wrong ("`@smol` implementers producing more fix rounds than they save",
  `016-round-one-cheap-tier.md:45` [verifier]) and which no kit record can
  measure by model today (HARNESS-FACTS.md:85). Choose it only together with the
  matrix's cost-first column, if the plan's 5-hour / weekly credit cap (x2
  appendix) becomes the binding constraint; under it, the observable is the
  fix-round rate per task.
- **(a′) Flash only for the briefs that carry `model: sonnet`** — a no-op under
  quality-first: the matrix moved all six cheap-tier seats to `standard` or
  `step-up`, so no unit would run on Flash; it either changes nothing or re-risks
  exactly the coding unit the matrix promoted. Rejected.

### 3.0.2 Evaluation against the evidence

Counts are of distinct spawned units (§ 4.1; the implementation-diff auditor is
one unit), six skills first, then with spec-review's seven roles, then with the
seven census-gap units.

| Criterion | **(b′) step-up buys max — recommended** | (b) by rank | (a) by model step |
|---|---|---|---|
| Units per tier, six skills | light 0 · medium 14 · heavy 5 | light 0 · medium 3 · heavy 16 | light 0 · medium 14 · heavy 5 (identical to (b′)) |
| Units per tier, with spec-review | light 0 · medium 18 · heavy 8 | light 0 · medium 4 · heavy 22 | light 1 · medium 17 · heavy 8 (the scout on Flash, if †R-12 stands) |
| Units per tier, all 33 (with the census gaps) | light 0 · medium 20 · heavy 13 | light 0 · medium 5 · heavy 28 | light 1 · medium 19 · heavy 13 |
| One `complexity` per spawn expresses it? | yes — a function of the (step, effort) cell alone | yes | yes |
| Max sessions per wave (§ 3.1) | at most 3 in a fixed-width wave (spec-review's lens panel and its triage spawns); the build wave and the confirmer fan-out — the kit's two largest — run at `high` | every wave at max width: the build wave (N developers, rounds 1–3), the discover panel (3), the review panel (3), triage (3), the confirmer fan-out (N) | same as (b′) |
| Credit cost | every spawn at 5.4's rate; 15 units rated `standard / high` (matrix and census gaps) run at `high`, not `max` — fewer thinking tokens and shorter spawns (direction certain, magnitude unmeasured — § 9 item 7) | every spawn at 5.4's rate and at `max`; no saving exists | light spawns at Flash's rate (~¼ of 5.4's until 2026-12-24, ~½ after) — reachable only via an `economy` unit |
| GLM's missing `medium` | handled by rounding effort `medium` up to `high` | avoided by rank, but the matrix never named `max` | one effort per tier |
| Quality-first posture | no role downgraded in model; nothing below the matrix's effort; the step-up is a real step in effort | nothing below today — and nothing above today for any standard unit | the economy role (the scout) on the small model; Factory's BYOK page: "Models below 30 billion parameters have shown significantly lower performance on agentic coding tasks" [stated: BYOK#understanding-providers]; Flash's size is not stated in the fetched pages [unverified] |
| Fidelity to spec-design D-017:21-23 ("the D-016 cheap tier maps to `light`") | **diverges** — the tier follows (step, effort), not the step alone; a `sonnet` brief would route to 5.4 (the safe direction). An ADR, never a silent edit (C-05) — § 4 | diverges (the cheap tier's `medium` effort would be medium, not light) | honoured as written |
| Round 4's "one model step up" | a real *effort* step, one tier above rounds 1–3 (5.4 @ high → 5.4 @ max) | not expressed: rounds 1–4 all heavy | as (b′) |
| What the matrix loses | the medium / high effort distinction for standard units (both → 5.4 @ high) | the model-step column and the effort `high` → `max` jump the matrix never made | the effort column inside each model step |

**Recommendation: (b′).** It uses all three tiers, it is the one rule a single
`complexity` argument can carry, and it is the only mapping under which the kit's
one escalation and its one judgment role sit visibly above the units they check —
at the price of 15 units running at GLM `high` instead of `max`, a price whose
size is unmeasured because no page states what `max` buys over `high` on GLM. If
the owner prefers by-rank anyway, (b) is safe for quality; choose it knowing it
is the configuration that failed 3 of 8 and that it does not make round 4 a step.

**The trade, stated plainly:** (b′) gives up Flash's cheaper per-token rate for
the light tier — about a quarter of 5.4's rate until 2026-12-24, about a half
after it; on this harness the matrix's model-step column buys nothing by itself —
only what reaches the spawn is the `complexity`, one tier name. Under the
quality-first matrix that saving is out of reach for (b′) and (b) alike: no
scored unit is light. The real cost of (b′) is the 15 `standard / high` units at
`high` rather than `max`; what it buys is a max population of 13 units instead of
28, and a build wave and a confirmer fan-out that never sit at `max`.

Ready-to-paste block for (a), should the owner prefer it (Flash at `high`, the
default Droid's catalog lists for it [local, `droid exec --help`], rather than
x2's `low`, so the economy tier is not cut twice):

```json
{
  "subagentModelSettings": {
    "lightModel": "custom:GLM-5.3-Flash-[GLM-Coding-Plan-Global]---Openai-0",
    "lightReasoningEffort": "high",
    "mediumModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "mediumReasoningEffort": "high",
    "heavyModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "heavyReasoningEffort": "max"
  }
}
```

**What no mapping can do on Droid** [stated: subagents.md, settings.md,
fetched 2026-12-01]:
choose a model per role inside a tier (every light spawn gets the same
configuration); express a *relative* "one step up from whatever the brief names"
(a def can only `inherit` or pin an absolute ID, and a BYOK pin needs the
machine-specific `custom:` ID, so it is not shippable in a kit); pass a `model` or
`effort` on the call (no such argument exists); put a `complexity` in a droid's
frontmatter (no such documented field — the field table lists exactly `name`,
`description`, `model`, `reasoningEffort`, `tools`, `mcpServers`).

**Orchestrator-session steps are not spawned at all.** Clarify rounds, the ask,
the research-gate call, the approve and tick-commit gates, spec-discover's stages
1 / 3 / 4 / 5, spec-review's dispatch and gate reading, spec-ship's and
spec-release's previews, `Mode: fast` inline implementation — the session does
these itself (HARNESS-FACTS.md:39 "Stages with user contact are always the
orchestrator session's own" [local, read 2b′′]; spec-discover SKILL.md:230
"Stages 1, 3, 4 and 5 are ALWAYS the session's"; x3 §7 lists the orchestrator as
"the most step-sensitive recorded"). For them the only levers are the session's
own model and effort: the top-level `model` and `reasoningEffort` keys in
`settings.json` [stated: settings.md, both absent today — local], `-r,
--reasoning-effort <level>` on the CLI [x2 local], or `/model` in session
[stated: BYOK]. Which effort each skill's session should run at under (b′) is
§ 4.3 — it is no longer "max for every session": only `/spec-define` and
`/spec-design` earn `max`; the other five run well at `high`.

### 3.1 Wave survivability — what concurrency costs, and who can change it

The memo's earlier drafts said nothing about this; the critique's should-fix #2
and the orchestrator's ruling M-2 add it. The kit's own glossary defines a wave as
"one concurrent run of the whole frontier" (`GLOSSARY.md:59` [local, read 2b′′]).
The kit's largest waves, in order of width:

1. **spec-build's ready wave** — one developer per runnable task, and the route
   fires all of them at once: "Spawn exactly the emitted payloads in ONE message —
   one developer each" (`skills/spec-build/SKILL.md:157-158` [local, read
   2b′′]). Its width is the frontier's, bounded only by the run budget —
   `BUDGET_SPAWNS = 30` per run and again per spec, `BUDGET_MINUTES = 120` per
   run (`skills/spec-design/scripts/specstate.py:862-863` [local, read 2b′′]);
   HARNESS-FACTS.md:87 names both defaults an open assumption that no recorded
   run measures [local, read 2b′′].
2. **spec-review's waves** — the three lens spawns in parallel
   (`wave1/spec-review.md:10`; "The review wave (`batch` …)",
   `skills/spec-review/contracts/run-sequence.md:145` [local, read 2b′′]); then
   triage per lens — three spawns on the quality brief — a crosslens pass, and
   "one independent confirmer per kept finding" (`run-sequence.md:126-127` [local,
   read 2b′′]), N = findings kept, no cap found in this pass; then the final
   assessment on the quality brief; with two fix rounds a fixer, ~2N verifiers
   and two fresh-eyes fix-reviews (`wave1/spec-review.md:11-15`: "Spawns per full
   run (no fix): 1 scout + 3 lenses + 3 triage + 1 crosslens + N confirmers +
   1 final = 9 + N").
3. **spec-discover's three panelists** — "the panel always runs as one wave of
   fresh, parallel, digest-only spawns" (HARNESS-FACTS.md:39 [local, read
   2b′′]; `skills/spec-discover/contracts/run.md:13`, `:121-135`).
4. **spec-design's shape wave** — plan ∥ tech ∥ qa at `**Effort**: large`, ONE
   merged designer payload at `**Effort**: standard` (spec-design D-024,
   `024-mechanical-effort-tier.md:10-16` [local, read 2b′′]); the approve-gate
   auditor spawns alone.

**The evidence, first-hand [first-hand].** On the owner's own plan, sub-agents
at glm-5.4 **max** reasoning: 8 concurrent heavy → **3 rate-limit failures**
(`model_rate_limited`), 5 survivors; 5 concurrent survived; one ~50-minute single
heavy run died with `model_provider_unavailable`; medium-depth runs completed
cleanly. The failing configuration — N concurrent sessions at `max` — is exactly
what (b) by-rank makes of every kit wave: the build wave (N developers, rounds
1–3), the discover panel (3), the review panel (3), the triage spawns (3) and the
confirmer fan-out (N) all sit at max, so "max sessions per wave" is the wave's
width. Whether a lower *effort* eases `model_rate_limited` is **unverified**: the
failures are equally consistent with a concurrency cap, which no tier setting
touches (§ 9 item 20).

**Under (b′), the largest number of simultaneous max sessions any fixed-width kit
wave holds is 3** — spec-review's lens panel (correctness, security and the
quality brief, all step-up / high under the orchestrator's ruling) and, if the
session fires them together, its three per-lens triage spawns on the quality
brief (the contract lists triage per lens as one step; whether the three spawn in
one message is not fixed by the kit — [inferred]). Every other wave:

| Wave | Spawns | At `max` under (b′) |
|---|---|---|
| spec-discover panel | 3 panelists (standard / high) | 0 — medium |
| spec-define analyst | 1 (standard / medium) | 0 — medium |
| spec-design shape wave, `**Effort**: large` | plan ∥ tech ∥ qa (all standard / high after †R-5) | 0 — three medium |
| spec-design shape wave, `**Effort**: standard` | 1 merged designer payload (standard / high) | 0 — medium |
| spec-design approve gate | 1 auditor, contract mode (step-up / high) | 1 — alone |
| spec-build ready wave | N developers, round 1 (standard / high) | 0 — plus **one per task at fix round 4** if such payloads ride the wave (step-up / high); no kit rule caps how many tasks sit at round 4 together, but each must first have failed three times |
| spec-build delivery pass | 1 auditor (step-up / high) | 1 — alone |
| spec-build delivery pass, light form (census gap; replaces the full `/spec-review` run when "out of proportion to the change") | correctness ∥ security ∥ quality briefs spawned directly on the diff (step-up / high · step-up / high · standard / high) | **2** |
| spec-review lens panel | correctness ∥ security ∥ quality (all step-up / high) | **3** |
| spec-review fast mode (`auto` default, ≤ 400 lines / ≤ 5 files; census gap) | 1 `general` reviewer on one of the three lens briefs (step-up / high) | 1 |
| spec-review triage | 3 per-lens spawns on the quality brief | **3** (if fired together) |
| spec-review confirm | N confirmers (standard / high) | 0 — medium |
| spec-review final assessment · loop-final | 1 on the quality brief, then 1 more after a fix loop | 1, sequentially |
| spec-review fix loop | 1 fixer + ~N verifiers (standard / high) + 1 fix-review on a lens brief (step-up / high, census gap) | 1 (the fix-review) |
| spec-ship | pr-text (standard / medium) + threads (step-up / high) | 1 |
| spec-release | 1 release-manager (step-up / high) | 1 |

Three is inside the range the evidence shows surviving (5 of 5) and well inside
the range it shows failing (3 of 8); it is not zero, and it is the price of the
ruling that the quality brief's heaviest job sets its cell (§ 4.1). Under by-rank
the same panel is still 3, but the build wave and the confirmer fan-out join it
at N.

**The kit's existing cushion is per spawn, not per wave** — and it is already in
the kit's favour. A rate-limited developer spawn "is not a failed
implementation": release the claim, spawn the task again, "count the retries:
three per task, then stop" (`skills/spec-build/SKILL.md:191-197` [local, read
2b′′]); "A failed call is not a round" (`skills/spec-review/contracts/run-sequence.md:45`
[local, read 2b′′]); and the agents' own rule, "Wait, then retry … Run the same
call again up to three times, pausing between tries" (`rules/engineering-rules.md:41-45`
[local, read 2b′′]). So the first-hand failures would not have burned a fix
round. What they cost is retries and wall-clock: each retry is a new `claim`
against the 30-spawn budget ("Spawns count twice, over the run and over the
spec's whole ledger" — `specstate.py:855-857` [local, read 2b′′]) and more
minutes against the 120-minute one. A wave failing 3 of 8 costs three retries; a
20-task spec at that rate spends about 27 of its 30 spawns on the first pass and
its retries, before any fix round [inferred from the two numbers].

**What the owner controls without a kit change:**

- **The three tier efforts** (§ 2's block) — the whole of (b′). Lower effort
  means fewer thinking tokens and shorter spawns; whether that eases
  `model_rate_limited` is unverified (above).
- **The session's own effort** per skill (§ 4.3), set with `-r, --reasoning-effort
  <level>` on `droid exec` or `/model` in the TUI (the exact TUI control is
  unverified — § 9 item 5).
- **`**Effort**: standard` on spec.md** — collapses spec-design's shape wave to
  one spawn (spec-design D-024) [local, read 2b′′]. A spec-authoring choice, not
  a settings one.
- **`--parallel N` on a headless `graph.py --run`** (default 1,
  `skills/spec-design/scripts/graph.py:3365` [local, read 2b′′]) — if a runner is
  ever written.
- **Spec sizing** — a frontier wider than five is where the failures began
  [first-hand]; smaller specs mean narrower waves.

**What would need a kit change:**

- **Wave sizes.** The "ONE message" rule (`skills/spec-build/SKILL.md:157`) →
  "at most K at a time"; a cap or batching on the confirmer fan-out
  (`run-sequence.md:126-127`) and on the review's lens / triage waves; and a
  named pause before re-spawning a rate-limited task — SKILL.md:191-197 says
  release and spawn again with no pause; the pause lives only in the agents' rule
  (`rules/engineering-rules.md:41-45`).
- **The run budgets.** `BUDGET_SPAWNS = 30` and `BUDGET_MINUTES = 120` live in
  `skills/spec-design/scripts/specstate.py:862-863` (and its replicas) — **not**
  in `rules/agent-limits.md`. That file holds the developer's fix-round cap (4)
  and self-check reruns (2) and the fixer's fix rounds (default 2), and it is a
  generated surface: `tools/kit-rules.py` injects it into the carriers' `§ Budgets`
  section (`rules/agent-limits.md:1-8` [local, read 2b′′]). Moving either default
  is an edit in `specstate.py` plus HARNESS-FACTS.md:87's re-verify rule.

---

## 4. How the kit would carry it on Droid

The kit cannot see `subagentModelSettings`, and it names no model id **for the
step** — "The kit names no model id; each harness dialect maps the brief's model
its own way" (spec-build D-052:18-21; the same rule in spec-design D-068 d4 and
D-087 d1). That rule is about the step, not a ban on a brief's `model:` line —
the same sentence presupposes the brief pins a model, and spec-design D-016 pins
`sonnet`; the frontmatter model-id guard is the rubric's (G6 / A3,
`tools/grade.py HARDCODED_MODEL`, `sonnet` exempt — `tools/grade.py:70-77` [local,
read 2b′′]). `complexity` is a tier *name*, not a model — but it is a Droid word
all the same. The kit's prose names no harness: "The kit names no harness in its
prose: the picker is a conditional clause, keeping the one-shape-for-every-harness
rule (D-035) intact" is the consequence cell of the **structured-ask** row at
`HARNESS-FACTS.md:39` [local, read 2b′′] (evidence: spec-define D-019,
spec-discover D-008) — scoped to the ask picker, not a kit-wide rule by itself;
the kit-wide statements are spec-design D-017's ("Every other harness runs the
SKILL.md playbook unchanged, which is exactly why this does not belong in it",
`017-droid-spec-mission-modes.md:12-14` [local, read 2b′′]) and D-035's
("per-run tiering still exists wherever the chosen runner supports it — it is a
property of the runner command, not a kit surface", `035-one-engine-no-dialects.md:23-25`
[local, read 2b′′]). So `complexity` belongs in the one place the kit keeps for
Droid (the carry path below), not in SKILL.md. **The reading rule for the matrix
owner under (b′): a `step-up` unit → heavy regardless of effort; every other unit
by effort (high or medium → medium; low → light).** Under (a) it would be: tier =
the unit's model step.

**The complexity table, completed** (sources: `/tmp/sdk-model-effort/wave2/matrix.md`
as regenerated 17:00, final for six skills, and — for the last seven rows —
`/tmp/sdk-model-effort/wave3/census-gaps.md` (wave 2d), whose cells are not yet
in the matrix; every cell is the **quality-first** column — where the analyst
stated no separate variant, the balanced value is shown and the matrix keeps
that fact; a `†C-n` / `†R-n` mark is a calibration ruling on the row, kept so the
cell can be traced back):

*4.1 — Spawned units: the ones a `complexity` reaches.* Tier under (b′) = the
rule above.

| Skill | Role | Lens / mode / round | Matrix quality-first (step / effort) | `complexity` under (b′) |
|---|---|---|---|---|
| spec-discover | panelist | visionary | standard / high †R-8 | **medium** |
| spec-discover | panelist | cynic | standard / high †C-5 †R-8 | **medium** |
| spec-discover | panelist | minimalist | standard / high †R-8 | **medium** |
| spec-define | analyst | intent lens (survey probe) | standard / medium †C-1 †C-2 †R-8 | **medium** |
| spec-design | analyst | research lens (web) | standard / high †C-1 †C-2 †C-8 | **medium** |
| spec-design | analyst | constitution lens | standard / medium †C-1 †C-2 †C-8 †R-8 | **medium** |
| spec-design | architect | tech lens (incl. converge delta re-ground repair) | standard / high †C-2 †R-5 (the analyst offered step-up; the ruling keeps standard) | **medium** |
| spec-design | architect | merged tech+plan spawn (`**Effort**: standard`) | standard / high †C-2 †R-5 (as above) | **medium** |
| spec-design | architect | plan lens | standard / high †R-5 | **medium** |
| spec-design | architect | tasks lens | standard / high †R-5 | **medium** |
| spec-design | tester | qa lens | standard / high | **medium** |
| spec-design | auditor | contract mode (the approve gate) | step-up / high †C-2 †C-5 | **heavy** |
| spec-design → spec-build | auditor | implementation-diff mode (boundary: spawned by spec-build; scored for coupling) — **one unit, listed under both skills** | step-up / high †C-5 †C-8 | **heavy** |
| spec-build | developer | round 1 (fresh implement of one task) | standard / high †C-5 †R-6 | **medium** |
| spec-build | developer | rounds 2–3 (re-brief with the failure digest) | standard / high †R-6 | **medium** |
| spec-build | developer | round 4 (the model step) | step-up / high †R-6 | **heavy** |
| spec-build | auditor | implementation-diff review (the delivery pass) — the same unit as the row above | step-up / high †C-2 †C-5 †C-9 | **heavy** |
| spec-ship | integrator | pr-text | standard / medium †C-2 | **medium** |
| spec-ship | integrator | threads | step-up / high †C-2 †C-5 | **heavy** |
| spec-release | release-manager | section tightening + trace + watch | step-up / high †C-5 | **heavy** |
| spec-review | scout | preflight map | standard / medium (wave 1 § 3, quality-first); the matrix's ruling †R-12 reads `economy / medium` | **medium** either way |
| spec-review | correctness | lens | step-up / high †R-11 (orchestrator's ruling: a lens miss is silent — the confirmer and triage only see reported findings) | **heavy** |
| spec-review | security | lens | step-up / high †R-11 (as above) | **heavy** |
| spec-review | quality | lens · triage (per lens, 3 spawns) · crosslens (1) · final assessment (1) — the heaviest job sets the brief's cell | lens standard / high †C-2 · triage step-up / high †C-2 · crosslens standard / medium †C-2 · final assessment step-up / high †C-2 → **step-up / high** | **heavy** |
| spec-review | confirmer | independent confirmation of one kept finding | standard / high †R-13 | **medium** |
| spec-review | verifier | rules on one fix per round | standard / high †R-13 | **medium** |
| spec-review | fixer | writes the fix (the only writer) | standard / high †R-13 | **medium** |
| spec-review (census gap) | correctness* | fast-mode `general` review — one combined lens on whichever of the three lens briefs the session picks, inline confirmation, no triage or confirmer (`auto` sends every diff of ≤ 400 lines / ≤ 5 files here) | step-up / high (confidence medium) | **heavy** |
| spec-review (census gap) | correctness* | fresh-eyes fix review (`fix-review`) — rides the lens brief the session picks; a NEW defect it misses reaches `merge` | step-up / high (confidence medium) | **heavy** |
| spec-review (census gap) | quality | fix-loop final assessment (`loop-final`) — the same brief and cell as the final assessment above, one more spawn per fix run | step-up / high (confidence medium) | **heavy** |
| spec-build (census gap) | correctness | light-form review — the spec-review correctness brief spawned directly on the diff when the full oracle run is "out of proportion to the change"; no triage, no confirmer, no oracle parse | step-up / high (confidence low) | **heavy** |
| spec-build (census gap) | security | light-form review — the spec-review security brief, same form | step-up / high (confidence low) | **heavy** |
| spec-build (census gap) | quality | light-form review — the spec-review quality brief, same form | standard / high (confidence low) | **medium** |
| spec-discover (census gap) | researcher | evidence pack (GitHub + web grounding) — no brief, no type, no model line; a generic spawn the session briefs in prose, or the session itself | standard / medium (confidence medium) | **medium** |

\* the census's unit label; the carrier is whichever lens brief the session
picks — all three are heavy under (b′), so the tier does not depend on the pick.

**The counts (M-4), taken mechanically from `matrix.md` (17:00) and the ruling
above.** Six skills: **20 rows, 19 distinct spawned units** — the auditor's
implementation-diff unit is one unit listed under spec-design and spec-build —
**light 0 · medium 14 · heavy 5** (6 heavy rows). spec-review: **7 units** (the
quality brief's four jobs are one brief, one cell) — light 0 · medium 4 · heavy
3. Together: **26 units — light 0 · medium 18 · heavy 8**. The seven census-gap
units (`census-gaps.md`, scored but not yet in the matrix): light 0 · medium 2 ·
heavy 5. **All 33: light 0 · medium 20 · heavy 13.** **No unit is light:** no
scored spawn has effort `low` — the only `low`-effort items are
orchestrator-session steps (4.2) and the developer's digest-file write, which
rides its spawn — so the first low-effort spawn to appear (a cost-first column,
or a unit not yet scored) would be the first light unit.

Riding a parent spawn, so they take the spawn's tier (the matrix keeps them for
the record): the developer's final-action digest-file write (alone: economy / low
→ light) and its blocked / typed-deviation reporting (alone: standard / medium →
medium). Not a unit: the auditor's converge mode (no spawn).

*4.2 — Orchestrator-session units: no `complexity` exists for them.* The session
does these itself (HARNESS-FACTS.md:39 "Stages with user contact are always the
orchestrator session's own" [local, read 2b′′]; spec-discover SKILL.md:230 "Stages
1, 3, 4 and 5 are ALWAYS the session's"). The only levers are the session's own
model and effort (§ 3), so the last column is the effort the unit wants, not a
tier. The session effort to choose per skill is 4.3.

| Skill | Orchestrator unit | Matrix quality-first (step / effort) | Effort the unit wants |
|---|---|---|---|
| spec-discover | stage 1 — context discovery (restate + one question) | standard / medium | medium |
| spec-discover | stage 2a — evidence pack (GitHub + web, optional neutral researcher) | standard / medium †C-1 | medium |
| spec-discover | stage 2b — panel dispatch, digest validation, labelled presentation | standard / low | low |
| spec-discover | stage 3 — trade-off matrix | standard / medium | medium |
| spec-discover | stage 4 — socratic refinement (single questions, soft cap five) | standard / high | high |
| spec-discover | stage 5 — handoff (author idea brief, collision ask, mechanical gate) | standard / high | high |
| spec-define | intake probe (step 1 scaffold-lite + step 2 probe dispatch) | standard / low | low |
| spec-define | grilling rounds (design tree, the grill's open questions, recommended answers, closures) | step-up / high †C-4 †R-2 | high — the step only by moving the whole session |
| spec-define | non-answer hard stop | standard / low | low |
| spec-define | authoring and validating intent.md (closures + the gate) | step-up / high †C-4 †R-2 | high — the step only by moving the whole session |
| spec-define | bugfix deltas path (as documented: none — only the Type header) | standard / low †C-8 | low |
| spec-define | handoff to spec-design | standard / low | low |
| spec-design | draft spec.md from intent (+ clarify loop; Tier/Effort/Mode/Type headers) | step-up / high †C-4 †R-2 | high — the step only by moving the whole session |
| spec-design | research-gate decision | standard / medium | medium |
| spec-design | constitution step (with the user; optional analyst constitution lens) | standard / medium | medium |
| spec-design | wave dispatch (frontier loop; digest validation; --native-agents route) | standard / low | low |
| spec-design | verify triage, repair routing, converge re-ground dispatch, decision propagation | standard / medium | medium |
| spec-design | contract-review orchestration at the approve stop | standard / high | high |
| spec-design | approve-gate presentation and freeze hand-off | standard / high †C-3 | high |
| spec-build | execute wave dispatch + re-brief round | standard / medium | medium |
| spec-build | fix-cap adjudication and consequential-stop asks | standard / medium | medium |
| spec-build | the delivery pass (proofs, regression, scope, clean, verifiers, mutate, dod, auditor dispatch, delivery block, summary) | standard / high | high |
| spec-build | tick, C1, C2, Status: done, retro, archive | standard / medium †C-3 | medium |
| spec-build | converge (re-ground is spec-design's; audit.py converge; appended tasks) | standard / medium | medium |
| spec-build | run-budget stop | standard / low | low |
| spec-build | worktree-isolation landing (--isolate worktree) | standard / medium | medium |
| spec-build | resume / orphan settlement | standard / medium | medium |
| spec-build | `Mode: fast` — inline implementation (the session implements each payload itself) | standard / high †R-7 | high |
| spec-review | intake + mechanical gate | standard / medium †R-10 | medium |
| spec-review | stage dispatch, handshakes, checkpointing, telemetry | standard / low †R-10 | low |
| spec-review | fix-round dispatch + re-verification | standard / medium †R-10 | medium |
| spec-review | presenting the merge recommendation (the stop ask) | standard / low †R-10 | low |
| spec-ship | preflight and status (stage entry) | standard / low | low |
| spec-ship | push on the user's yes | standard / medium †R-4 | medium |
| spec-ship | PR draft from the spec's records | standard / medium †C-4 (the "(thin)" step-up variant was dropped by †R-3) | medium |
| spec-ship | CI read and triage | standard / medium | medium |
| spec-ship | owner rulings (ship.py rule) | standard / low | low |
| spec-ship | fix-round dispatch and evidence | standard / medium †C-3 | medium |
| spec-ship | re-pointing the record after a squash-merge | standard / low | low |
| spec-release | collect | standard / low | low |
| spec-release | version-bump proposal | standard / medium †C-4 (the "(thin)" step-up variant was dropped by †R-3) | medium |
| spec-release | notes step around the spawn (bump/notes --write, show digest, replace, --check) | standard / medium | medium |
| spec-release | preflight | standard / low | low |
| spec-release | cut (release commit + annotated tag + record commit) on yes 1 | standard / medium †R-4 | medium |
| spec-release | publish (branch push + tag push + GitHub release) on yes 2 | standard / medium †R-4 | medium |
| spec-release | verify and the post-release checklist | standard / low | low |

Two corrections to the earlier drafts of this table: (i) spec-review's triage
editor and final assessment are **spawned**, on the quality brief
(`skills/spec-review/contracts/run-sequence.md:119` "Triage editor, final
assessor | `spec-review-quality` (read-only), with `systems.triage` ahead of the
ask" [local, read 2b′′]; matrix ruling †R-10) — they are in 4.1, not "not
spawned"; (ii) `Mode: fast` inline implementation **is** in the matrix (ruling
†R-7 added it as a spec-build orchestrator row at standard / high). Every gate,
preview and user-contact step outside these rows is the session's and is not
separately scored.

*4.3 — Session recommendation per skill under (b′) (M-8).* Model: glm-5.4 for all
seven sessions — nothing stronger exists on the plan, and 5.3 is older and
costlier (§ 3). Reasoning effort: the matrix's step-up orchestrator units have
nothing to step to in model, so the step is spent as effort, and a skill's
session recommendation is the maximum over its own steps (matrix C-4 / R-9).

| Skill | Session model · effort | Why |
|---|---|---|
| /spec-discover | glm-5.4 · **high** | orchestrator units medium ×3, low ×1, high ×2; no step-up at session level; the session sits level with its panel's tier (medium = 5.4 @ high) |
| /spec-define | glm-5.4 · **max** | step-up / high on the grilling rounds and on authoring intent.md (†C-4 †R-2) — the step is spent as effort; these are the opening units, so set it before the first unit runs |
| /spec-design | glm-5.4 · **max** | step-up / high on "draft spec.md from intent" (†C-4 †R-2); high on contract-review orchestration and the approve gate |
| /spec-build | glm-5.4 · **high** | every orchestrator unit is standard; high on the delivery pass and `Mode: fast`; the step-ups are spawns (the auditor, round 4), which under (b′) outrank the session |
| /spec-review | glm-5.4 · **high** | the orchestrator keeps medium ×2 and low ×2 (intake + gate; stage dispatch; fix-round dispatch; presenting the recommendation); every step-up is a spawn (the three lens briefs) |
| /spec-ship | glm-5.4 · **high** | no step-up orchestrator unit (the PR draft is standard / medium after †R-3); the rest low / medium; the step-up (threads) is a spawn |
| /spec-release | glm-5.4 · **high** | same shape; the step-up (the release-manager) is a spawn |

**What "one global session effort setting" implies.**

1. **The session's effort is one value for the whole session.** No kit table and
   no tier table can vary it per unit — 46 orchestrator units across the seven
   skills, one effort each session — so it is a **per-session manual choice** made
   when the session for that skill starts (`-r, --reasoning-effort <level>` on
   `droid exec`, or `/model` in the TUI — the exact TUI control is unverified,
   § 9 item 5), and it must be set before the first unit runs, because the
   opening units of `/spec-define` and `/spec-design` are the step-up ones.
2. **The owner cannot give one skill `max` and another `high` without changing
   the setting between skills.** The persistent lever is one top-level
   `reasoningEffort` key in `settings.json` [stated: settings.md] — one value for
   every session. Two ways to live with that: leave it at `high` and raise the
   two sessions that earn it (`/spec-define`, `/spec-design`) by hand at start;
   or leave it at the model default (inferred `max` — § 1) and accept every
   session at `max` — the zero-effort alternative, the costliest, safe for
   quality, and what the earlier draft recommended for all seven. Whether Droid
   can pin a session effort per skill or per command is not shown in the fetched
   pages [unverified — § 9 item 21].
3. **It is also the default for every spawn that escapes routing** — all of them
   while the tier keys are unset (§ 1), and any custom kit droid spawned without
   `complexity` once `tools/sync.sh` has installed the defs (hazard 1 and hazard
   4 below). Under (b′) with all three effort keys written, that escape hatch is
   hazard 1 only; a session deliberately set to `low` would silently lower a
   mis-routed spawn.
4. **"Heavy reads as as good as the orchestrator" holds only for the two `max`
   sessions.** In the other five the heavy tier (5.4 @ max) sits *above* the
   session (5.4 @ high) — which is the intended shape under (b′): the step-up
   spawn outranks the session that dispatched it.

**What the completed tables say.**

- **Tiers (4.1): six skills, 19 distinct spawned units in 20 rows — heavy 5 ·
  medium 14 · light 0; with spec-review, 26 units — heavy 8 · medium 18 · light
  0; with the seven census-gap units, 33 — heavy 13 · medium 20 · light 0.** Per
  role, six skills: heavy — the auditor (both modes, one of them shared
  with spec-build), the developer's round 4 alone, the integrator's threads mode,
  the release-manager; medium — the panelist (all three angles), the analyst
  (both skills' lenses), the architect (all four payloads, after †R-5), the
  tester, the developer's rounds 1–3, the integrator's pr-text mode. spec-review:
  heavy — correctness, security, the quality brief; medium — scout, confirmer,
  verifier, fixer. Census gaps: heavy — the fast-mode `general` reviewer, the
  fresh-eyes fix review, the loop-final assessment, the light-form correctness
  and security lenses; medium — the light-form quality lens, spec-discover's
  researcher. **Split across one archetype** (one brief, two tiers): the
  developer (rounds 1–3 medium, round 4 heavy) and the integrator (pr-text
  medium, threads heavy).
- **Efforts (4.2): 42 orchestrator units in six skills — low 13 · medium 20 ·
  high 9**, of which **3 are step-up** (spec-define ×2, spec-design ×1); spec-review
  adds 4 (low 2 · medium 2). One session effort serves every unit of a skill —
  hence 4.3, not "max everywhere". Over-spending thinking on the low units when
  the session sits at `high` is unquantified (§ 9 item 7).
- **Round 4 is one tier above rounds 1–3 under (b′), by construction** — rounds
  1–3 are medium, round 4 is heavy, and no extra rule is needed to make the step.
  The kit's "rounds 2–3 keep round 1's tier, whether the developer is resumed or
  re-spawned" rule still has to be written for the resume case; under the
  *balanced* column round 1 would be medium and rounds 2–4 heavy, so it has to be
  written either way.
- **No `economy` unit exists under quality-first** except the spec-review scout if
  ruling †R-12 stands — so no cell contradicts (b′). Today's briefs put six
  seats on economy (the spec-define analyst, the spec-design analyst's two lenses,
  the spec-build developer's rounds 1–3), and under spec-design D-017's sentence
  ("the D-016 cheap tier maps to `light`") they would all be **light**. The
  matrix's quality-first column moves every one to standard or step-up — and
  even a `sonnet` brief would route to 5.4 under (b′) (its effort, not its step,
  picks the tier): the safe direction. `economy` survives only in the cost-first
  column, which needs mapping (a).
- **A role's heaviest lens does not force one tier on its others — it splits
  them** (the developer and the integrator above). That decides the carrier: one
  def or one brief line per archetype cannot hold a split, because one
  frontmatter serves every lens of the archetype — spec-design D-036 records that
  trade, not a prohibition ("task-breaker's cheap tier folds into designer
  (inherit) — the price of one-archetype-per-doc", `036-five-archetypes-lens-payloads.md:21-23`
  [verifier]). Only a per-payload value can.
- The first draft's provisional cells are superseded: analyst light → medium;
  developer light → medium (rounds 1–3) / heavy (round 4); auditor "medium,
  leans heavy" → heavy; integrator "medium, leans light" → medium / heavy;
  release-manager "medium" → heavy (the matrix steps it up); architect "heavy
  under quality-first" → medium after †R-5. spec-review's cells are now the
  matrix's (rulings †R-10 … †R-13), not first-draft leans.

**Where a per-role model step + effort may live under the kit's own rules.** The
first draft said "the only carrier is SKILL.md prose". Checked against the kit,
that is half right: SKILL.md may carry the *step* in harness-neutral words; the
Droid half — the `complexity` argument, `worker` / `explorer`, the tier table —
may not live there. Today no skill text says what to pass: the only occurrence
of the word `complexity` in any SKILL.md is an unrelated phrase at
`skills/spec-review/SKILL.md:148` [local].

The rules that decide it (every D-number from here to the Hazards is spec-design's
unless it names another skill — a bare number is ambiguous in this kit, § 8 item 5):

- **C-03** (`AGENTS.md`): the harness-neutral core — `scripts/`, agent briefs,
  `protocol/`, templates — never calls a harness API or branches on which
  harness runs it; per-harness surface (install layout, agent-def dialects,
  manifests) is generated under `tools/`.
- **HARNESS-FACTS.md:36**: "The Droid adaptation lives in
  `references/droid-modes.md`, not SKILL.md; model steps ride the Task call's
  `complexity` argument instead of a def-level model" — spec-design D-017's
  Decision (`017-droid-spec-mission-modes.md:16-18` [local, read 2b′′]).
- **HARNESS-FACTS.md:39** (the structured-ask row, quoted at the top of this
  section) and the two decisions behind the no-harness scope, D-017
  (`:12-14`) and D-035 (`:23-25`). Confirmed: no `skills/*/SKILL.md` contains
  the word "Droid" or "droid" [local, grep].
- **The kit's one existing carrier**: the round-4 fix payload's `Model:` line —
  `MODEL_STEP_LINE`, `skills/spec-design/scripts/graph.py:306-311`, written into
  the header block beside `spec_dir` / `repo` / `skill_dir` (`:1739-1745`;
  spec-design D-068 d1, amended by D-087 d3) — and the `--runner` placeholder
  `{model}`, which takes `<model>+1` on that round (`:1579-1586`; spec-design
  D-087 d1) [verifier]. Both name a step relative to the brief: no model id, no
  harness.

Four candidates:

1. **A harness-neutral "model step / reasoning level" line in every spawn
   payload, resolved per harness — the D-068 pattern generalized.**
   *Fits* C-03 (written by `graph.py`, a harness-neutral script; names no
   harness, no model id, no harness argument), HARNESS-FACTS.md:39, D-068 d4 /
   D-087 d1 (the step stays relative) and D-035 (one payload shape; no dialect).
   It is the only candidate that reaches every route — fallback spawn,
   `--native-agents`, and a headless `--runner`, where no orchestrator reads
   SKILL.md (D-087's reason) — and the only one that can carry a **per-lens**
   value, which table 4.1 needs. Two cautions: the word — the kit's **Effort**
   is the effort tier (`**Effort**: tiny | standard | large`, spec-design D-024),
   so the line needs its own term: **reasoning level** (Droid's `reasoningEffort`,
   omp's "thinking-level"), e.g. `- Model step: standard` / `- Reasoning level: high`,
   with a `GLOSSARY.md` entry; and D-035's "not a kit surface" — the ADR must say
   it extends D-068 / D-087, which already crossed that line for the step.
2. **A recreated `references/` tier file holding the Droid half: "(step,
   reasoning level) → `complexity`".**
   *Fits* spec-design D-017's Decision and HARNESS-FACTS.md:36 verbatim — the
   file the kit's records still name. It does not exist: deleted in `1949401` as
   `skills/spec-to-prod/references/droid-modes.md` at the spec-to-prod split,
   never replaced; `mission-brief.md` is equally absent; the three citations are
   the only hits [verifier #7, confirmed]. It violates nothing: it is
   documentation, not a script branch (C-03's list is `scripts/`, briefs,
   `protocol/`, templates), and not a workflow dialect (D-035 deleted executable
   forms). It names the harness — which is what D-017 decided a `references/`
   file is for. Contents: (1) the (b′) rule in full — *a step-up unit → heavy
   regardless of effort; every other unit by effort (high or medium → medium;
   low → light)* — and the note that a `sonnet` brief therefore routes to 5.4;
   (2) "pass `complexity` on every Task call, never omit it" and the two
   omitted-`complexity` defaults (hazard 1 below); (3) "read-only roles spawn as
   `explorer` **with** an explicit `complexity`, write-capable roles as `worker`
   with one" (hazard 2); (4) "fix rounds 2–3 keep round 1's tier whether the
   developer is resumed or re-spawned; round 4 is `heavy` — or, where the
   owner's table offers nothing stronger, the run output says so" (the kit's
   existing rule, restated); (5) "the tier's model and effort are the owner's
   settings; the kit names only the tier"; (6) the re-verify note
   (HARNESS-FACTS.md:65 still leans on the file). *The file's name:* the default
   is D-017's own, `references/droid-modes.md` — zero surprise, and it makes
   HARNESS-FACTS.md:36 and :65 true again as written. The alternative, worth the
   owner's thought, is a harness-neutral name (`references/model-tiers.md`) with
   one section per harness, because the same "(step, effort) → tier" question
   recurs on omp, Claude Code and zcode (§ 6); either way D-017's Decision is
   amended and HARNESS-FACTS.md:36 / :65 corrected. The ADR **amends D-017's
   mapping sentence** — under (b′) the tier follows (step, effort), not the step
   alone: a new ADR, never an edit (C-05). D-017 wanted "SKILL.md carries only a
   pointer section"; the pointer that survives "no harness in its prose" is a
   conditional clause that **names the file** — e.g. "where the harness routes
   spawns by a tier, its mapping is in `references/droid-modes.md`" (or the
   neutral name, if chosen) — so a Droid orchestrator in `/spec-build` finds
   something. No test pins the `references/` directory's contents today
   [local, grep over `**/tests/**`; not re-read in 2b′′ — the verifier's table
   does not list it].
3. **SKILL.md prose naming the step but never the harness argument.**
   *Fits as a pointer, and only as a pointer.* Precedent: spec-build SKILL.md §
   Fix rounds names the step and resolves it "by harness" without naming a
   harness or an argument (`skills/spec-build/SKILL.md:238-244` [local, read
   2b′′]); instructions carry no `D-###` (spec-build D-060 d3,
   `060-skill-keeps-the-happy-path.md:25-29`; mirrored in spec-review D-030).
   *As the primary carrier it breaks the kit's own reasons*: a per-lens
   step/effort table in SKILL.md would be a second source beside the brief's
   `model:` line (spec-design D-017: "single-sourced") and beside the payload;
   it dies with the process that printed it and never reaches a headless runner
   (spec-design D-068 "Why", D-087 Context); and it would be copied into every
   self-contained skill that spawns. Naming `complexity`, `worker` or Droid
   there would break HARNESS-FACTS.md:39 and D-017. *Needs*: one or two sentences
   per spawning skill — "honor the payload's line by harness" — nothing more.
4. **The generated droid defs carrying a default tier.**
   *Unverified — and inert by the kit's own rule.* The def field table lists
   exactly `name`, `description`, `model`, `reasoningEffort`, `tools`,
   `mcpServers` — no `complexity`; how an unknown key is treated is not
   documented [stated: subagents.md field table; the rest unverified].
   `reasoningEffort` (`low`/`medium`/`high`, no `max`) is "Ignored when `model`
   is `inherit`" [stated], and `render_droid` writes `model: inherit`
   unconditionally (`tools/agent-defs.py:169`; spec-design D-015:17-19 "Droid
   defs never pin models") — so a def-level effort is dead on arrival; making it
   live needs a pinned model, which on BYOK is the machine-specific `custom:` id
   (not shippable; D-015's load-error reason). One def per archetype also cannot
   hold the per-archetype split (spec-design D-036's recorded trade). As a
   *generated* per-harness surface it is C-03's sanctioned place, so a generator
   change is allowed in principle — once Factory documents a field. *Needs
   today*: nothing (`DroidDefsTests::test_names_valid_and_model_inherits` stays).
   *If a default-tier field is ever documented*: a `render_droid` change and
   test, an ADR, and still an explicit `complexity` on the call for the split
   and for the built-in `worker` / `explorer` fallback — the owner's only route
   today.

**Recommendation: (1) + (2), with (3) as the pointer and (4) unused.** The
payload line is the single source — harness-neutral, mechanical, per lens,
reaching every route; the tier file is the one place the Droid argument is
named; SKILL.md keeps one harness-neutral sentence; the defs stay `model:
inherit`. Nothing here is implemented; all of it is the owner's decision.

**What the carry path costs — per skill (M-3).** "One spec-design ADR covers it"
undercounted by the kit's own rules. Decisions are append-only ADRs **in each
skill's `decisions/`**, and "every divergence from a doc contract gets its own
entry rather than a silent edit (C-05)" (`AGENTS.md:65-67`); "each
`skills/<name>/` ships alone … content used by several skills is duplicated on
purpose and pinned by tests" (`AGENTS.md:62-64`). So each skill that spawns
needs its own ADR for its payload contract and tests, and its own copy of the
tier file where it needs the mapping — which is every spawning skill. Today only
four skills ship a `references/` directory (`ls -d skills/*/references` →
spec-define, spec-design, spec-discover, spec-review [local, read 2b′′]);
spec-build, spec-ship and spec-release ship none, and skill-dir resolution
prefers the running SKILL.md's own directory (HARNESS-FACTS.md:47), so a file
under spec-design is unreachable from the skill with the largest wave.

| Skill | ADR it needs (next free number = highest file + 1 by `ls`, confirm the skill's INDEX) | Payload contract and tests it needs | `references/` today | Copy of the tier file? |
|---|---|---|---|---|
| spec-design | **D-097** (highest file 096; `INDEX.md:18` already says "D-097 is the latest" — stale today [verifier #9]; record the **D-094 gap** — no `094-*.md` exists in tree or history while `INDEX.md:5` notes only D-077 [critic #12]) — amends D-068 d1 (every payload, not round 4 alone), D-087 d1 (a reasoning-level placeholder, if headless runs must carry it) and D-017's mapping sentence (the whole (b′) rule); decides the per-lens (step, reasoning level) table's home — `protocol/` lens sections or `contracts/` — that `build_payload` reads | master `graph.py` `build_payload`; `Exec006RunnerTemplateTests` (`skills/spec-design/tests/test_graph.py:1753` [local, read 2b′′]) | `constitution.md`, `sizing.md` | yes — the file's master (its architect is medium after †R-5; its auditor heavy) |
| spec-define | **D-027** (highest 026) | its byte-identical `graph.py` replica (`skills/spec-define/scripts/graph.py` [local, read 2b′′]) + ParityTests; the analyst's payload opens with the line | `grilling.md` | yes — the analyst is a medium spawn |
| spec-build | **D-075** (highest 074) — its own payload decision (the D-066 precedent: "a fix-round payload states the rounds' arithmetic …", `066-…md` [local, read 2b′′]); `contracts/execution.md:7-8` defers the round-4 `Model:` line to SKILL.md § Fix rounds | `Gate006WaveAndFixRoundTests` (`skills/spec-build/tests/test_execute_gates.py:729` [local, read 2b′′]) — asserts a first run names no model — rewritten; its `graph.py` replica + ParityTests | **no `references/` directory** — created by this change | yes — the largest wave: rounds 1–3 medium, round 4 and the auditor heavy |
| spec-discover | **D-014** (highest 013) | a clause of `contracts/run.md` (no emitter ships) | `quickstart.md` | yes — the panel is three medium spawns |
| spec-review | **D-032** (highest 031) | the ask payload / `contracts/run-sequence.md` "Who runs each role" (`:117-122` [local, read 2b′′]) — one tier per brief; `test_review_orchestrator.py:1025` `test_reader_briefs_grant_files_only` untouched if the line rides the ask, not the brief's frontmatter | `quickstart.md` | yes — three heavy briefs (correctness, security, quality), four medium |
| spec-ship | **D-011** (highest 010) | a clause of `contracts/run.md` (no emitter ships) | **no `references/` directory** — created by this change | yes — pr-text medium, threads heavy |
| spec-release | **D-009** (highest 008) | a clause of `contracts/run.md` (no emitter ships) | **no `references/` directory** — created by this change | yes — the release-manager is heavy |
| root (not a skill ADR) | — | `tools/tests/test_parity.py` pin for the seven byte-identical copies of the tier file; the `GLOSSARY.md` entry (**reasoning level**); `HARNESS-FACTS.md:36` and `:65` corrected (they cite a file that does not exist) | — | — |
| optional | one ADR per skill | only if the request's reasoning level should be ledgered: one ADR per skill amending spec-design D-075 / spec-build D-055 plus the `LEDGER_FIELDS` edit (the `tools-reported` precedent, spec-design D-076) — never an edit of those ADRs | — | — |

In one line: **seven skill ADRs (one per spawning skill), seven copies of the
tier file — three new `references/` directories — one parity pin, one glossary
term, two HARNESS-FACTS rows**, plus the optional ledger ADRs. The kit's next
free numbers above are read from the directories, not from each skill's INDEX.
One self-containment wrinkle the census raises (`census-gaps.md`, light-form
units): spec-build's light-form review spawns **spec-review's** three lens
briefs, which spec-build does not ship (`skills/spec-build/agents/` holds
`auditor.md` and `developer.md` only), so on Droid the light form's tiers
(heavy, heavy, medium) must come from spec-build's own copy of the tier file and
its own payload clause — never from spec-review's.

**Hazards**

1. **Two different defaults when `complexity` is omitted.** A `worker` with no
   `complexity` lands on the **medium** tier ("When you invoke a built-in droid
   without setting `complexity`, it uses its default tier" [stated]). A *custom*
   droid (any kit def, once installed) with `model: inherit` and no `complexity`
   gets no tier and falls to the **session's** model and effort (step 3 of the
   stated resolution order) [inferred from the stated order]. Today neither
   matters; the moment tiers are set, an omitted argument silently re-routes — and
   the kit's scripts never issue the call, so the carrier is whatever the
   orchestrator reads: the payload line and the tier file above, never a script.
2. **`explorer` is read-only and it is the light one.** The kit's read-only roles
   are precisely its judgment roles — the auditor, the correctness / security /
   quality lenses, the confirmer and verifier (spec-design D-012/D-016's
   "adversarial judgment is the one role with no mechanical backstop"). Spawning a
   lens as `explorer` without `complexity` puts it on the lowest tier — under
   (b′), 5.4 @ `low`, the one rung the kit never chose for a judgment role. The
   fix is `explorer` **plus** an explicit `complexity` — "unless the parent
   overrides `complexity`" [stated] — which keeps the harness's read-only clamp
   and the right tier. Read-only is not the same as light.
3. **Tiers collapse if the efforts are left unset.** Precisely: `inherit` is the
   default of the `*Model` keys only, and the `*ReasoningEffort` keys default to
   "Parent/model default" [stated]. Under (b′) all three tiers share one model —
   the session's — and "a routed tier preserves the parent's active effort when
   it uses the same model" [stated]: omit the `*ReasoningEffort` keys and every
   tier runs at the session's effort (probably `max`) while the table looks
   configured. A tier cannot change effort alone unless its effort key is written
   or its model differs from the session's.
4. **The kit's model line is inert on Droid, and a future sync changes the
   default.** `render_droid` forces `inherit`; `model: sonnet` reaches no Droid
   spawn. And because `~/.factory` exists, the next `bash tools/sync.sh` would
   install the 15 kit droid defs (optional roots install only when the harness's
   config home exists — HARNESS-FACTS.md:24; spec-design D-015) [inferred from the
   stated rule + local state]; from then on `subagent_type: spec-developer` is
   valid, the `--native-agents` route opens, and a named kit droid spawned without
   `complexity` falls to the session (hazard 1), not to medium.
5. **Spec Mode blocks write-capable spawns.** "When the parent session is in Spec
   Mode, subagents are restricted to read-only operations and low-risk shell
   commands; file edits and file creation are disabled" [stated, fetched
   2026-12-01: subagents.md § Autonomy level] — the kit's spec-design D-017
   recorded this empirically; it is confirmed externally. A write-capable role
   (developer, architect, tester, analyst, fixer) needs an Auto-mode orchestrator.
6. **A resumed developer's tier is not documented.** `resume` exists ("the session
   ID of an earlier subagent, to send it a follow-up with its prior context"
   [stated]); "On `resume`, Droid resolves the subagent's autonomy again" is
   stated for autonomy only — whether model and effort are re-resolved from the
   current tier table is not documented [unverified]. Pass `complexity` on the
   resume call too.

---

## 5. One probe to run after saving

Per the kit's convention (HARNESS-FACTS.md:70, :85): read the model off the
harness's own session/spawn record, never an agent's self-report. Sound in
principle — and it is the only way to verify routing, because no six-skill unit
is light under (b′) and the two tiers the table uses are `medium` and `heavy`
(plus `light` only for the scout under (a)). This is the critique's minimal
version [critic #6]: locate the record first, three calls one at a time, Check 1
folded into the first call, and a plain statement of what effort verification
depends on. The probe uses a **scratch** settings file and glm-5.3 as a visible
marker, so nothing persists and every outcome is tellable apart from the session.

**Step 0 — find the record, before anything else.** From a scratch directory,
run one trivial `worker` spawn and find where Droid wrote it: the subagent card
in the TUI, or the file under `~/.factory/` whose name or contents carry the
returned `session_id`. **Where Droid displays or stores a subagent's resolved
model and reasoning effort is UNVERIFIED** (§ 9 item 5) — the `session_id` is
stated to be returned ("a foreground result reports it as `session_id`" [stated:
subagents.md § Invoking custom droids, fetched 2026-12-01]), the TUI location and
the on-disk path are not. If neither shows a model *and* an effort, the probe
cannot verify effort and step 2 degrades to model-only — stop and say so.
**Which half may be unverifiable today: the effort half.** In call 2 the only
difference between "heavy routed" (5.4 @ `max`) and "fell back to inherit" (the
session, 5.4 @ `low`) is the *effort*; if the record shows the model but not the
effort, call 2 can neither pass nor fail, and the (b′) medium / heavy distinction
rests on the docs' word until Droid shows the effort.

**Probe file** — `/tmp/sdk-model-effort/probe-settings.json` (probe only; the
marker is glm-5.3, a model the owner never runs in earnest):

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

**Step 1 — session on a configuration no tier has.** `droid exec --settings
/tmp/sdk-model-effort/probe-settings.json -m
custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0 -r low '<prompt>'` (flags
[x2 local, `droid exec --help`, Droid 1.24.0: `-m, --model <id>`, `-r,
--reasoning-effort <level>`, `--settings <path>` "Path to runtime settings file
merged for this process only"]; whether `-m` accepts the `custom:` id is the same
inference § 2 marks — if it refuses, start the TUI, pick glm-5.4 in `/model`,
effort `low`). Prompt: "Using the Task tool only, make exactly three `worker`
calls, one at a time, waiting for each result before the next, each with the
prompt `Reply with exactly the word OK. Do not call any tool.`: call 1 with
`complexity` `medium`; call 2 with `complexity` `heavy`; call 3 with **no**
`complexity` argument. Then print the three `session_id` values and nothing
else." Run from a scratch directory, not the kit repo.

**Step 2 — read the record, not the reply.**

| Call | `complexity` | Expected on the record | Proves |
|---|---|---|---|
| 1 | `medium` | glm-5.3 at `high` | the `custom:` id is accepted (**Check 1**, folded in — the old `/settings` → Subagents look, which existed only on the interactive route) and the medium tier routes — the model alone settles it |
| 2 | `heavy` | glm-5.4 at `max` | the heavy tier routes — **only if the record carries effort**; on model alone it is indistinguishable from inherit (the session is 5.4 @ `low`) |
| 3 | omitted | glm-5.3 at `high` | the `worker` default is medium, not the session; if it shows 5.4 @ `low`, read the call's arguments in the session transcript — the orchestrator may have added a `complexity` |

**Pass** = calls 1 and 3 show 5.3, call 2 shows 5.4 @ `max`. Dropped from the
earlier draft's five calls: the Flash call (no unit is light under the owner's
posture; add it only when cost-first is wanted) and the `explorer` call (it tests
a rule the kit's fallback route does not use unless the owner adopts "read-only
roles spawn as `explorer` with an explicit `complexity`" — then add it back as
call 4). Sequential, not five in one message: the first-hand evidence puts five
concurrent at the edge (§ 3.1), and a `model_rate_limited` inside the probe would
read as a routing failure. Never accept "I am running on …" from the agent.

**Step 3 — in the kit, after the real block is saved.** One real spawn per tier
the table uses under (b′): `medium` — a spec-discover panelist payload (or a
spec-build round-1 developer payload); `heavy` — a spec-design contract-mode
auditor payload (or a spec-review correctness-lens payload). Read each off the
record the same way; copy the resolved model into the eval result's free text —
no carrier field exists for it (x3 §7; HARNESS-FACTS.md:85). Then delete the
probe file; the persistent settings were never touched.

---

## 6. Per-harness expressibility

From x2. "Re-fetched" = the Wave 2b author read the page; "x2-stated" = x2's
label, not re-fetched in wave 2.

| Harness | Def-level model | Def-level effort | Per-call override | Relative "one step up" expressible? | Source URL | Label |
|---|---|---|---|---|---|---|
| Factory Droid | `inherit`, or an absolute ID (BYOK: the machine-specific `custom:` ID); a pin "bypasses complexity routing" | `reasoningEffort` — `low`/`medium`/`high` only, and "Ignored when `model` is `inherit`"; `max` is not a def value | `complexity` `light`/`medium`/`heavy` only; no `model` or `effort` argument on Task | Only at the spawn call: `complexity: heavy` → the owner's tier table. Never in a def | https://docs.factory.com/harness/subagents.md ; https://docs.factory.com/droid-cli/settings.md | stated, re-fetched 2026-12-01 (verifier #12–#14) |
| Claude Code | `sonnet`, `opus`, `haiku`, `fable`, a full model ID, or `inherit` | `effort`: `low`, `medium`, `high`, `xhigh`, `max` ("available levels depend on the model"; "Overrides the session effort level, but not the `CLAUDE_CODE_EFFORT_LEVEL` environment variable") | per-invocation `model` (alias only) and `effort` (Claude Code ≥ v2.1.292) | Semi-relative: a family alias resolves to the parent's version when same-family — never one above it | https://code.claude.com/docs/en/sub-agents | stated, re-fetched 2026-12-01 — the first draft's fetch cut the page's middle; the verifier read the per-invocation `model` / `effort` sentences (#17) |
| omp | a role alias (`@smol`, `@slow`, `@default`, …) or `provider/model-id`; CSV or array | `thinking-level` / `thinking` "selects the agent's configured effort". `low`/`medium`/`high` are valid but **not the whole vocabulary**: the selector-suffix list is `off` \| `minimal` \| `low` \| `medium` \| `high` \| `xhigh` \| `max` \| `auto` \| `inherit`; the frontmatter field's own token list is not enumerated in the docs | per-call `model` exists but is off by default (`task.perCallModel: off`); coarse `effort` hint `lo`/`med`/`hi` only with `task.enableEffort` (default `false`) | Yes — as a role: `@slow` → the user's `modelRoles` | https://raw.githubusercontent.com/can1357/oh-my-pi/main/docs/task-agent-discovery.md ; …/docs/models.md | both pages re-fetched 2026-12-01 (verifier #18) |
| OpenCode | `provider/model#variant` only | only as that model's `#variant` or a provider setting | No — the `subagent` tool takes agent ID, description, prompt | No — absolute IDs only | https://opencode.ai/docs/agents/ ; https://opencode.ai/docs/models/ ; https://opencode.ai/docs/tools/ | agents page re-fetched 2026-12-01 (verifier #20); models and tools pages x2-stated |
| Kilo | `provider/model-id` | no dedicated field; a pass-through provider option (e.g. `reasoningEffort`, OpenAI example) | not found (Task tool page not fetched) | No | https://kilo.ai/docs/customize/custom-subagents | x2-stated / not found; not re-fetched |
| Antigravity (agy) | a tier: `inherit`, `flash`, `pro` | no field in the frontmatter table | `invoke_subagent` ("the specified model tier"; parameters not listed) | `pro` is a ceiling, not a relative step (its `flash`/`pro` *is* a relative tier vocabulary — no provider id) | https://antigravity.google/docs/subagents/ | re-fetched 2026-12-01 (verifier #20); `invoke_subagent` parameters not listed |
| zcode | "Inherit" or a specific model | `thoughtLevel` (camelCase) — "only applies when `model` is set"; with an inherited model the primary Agent's reasoning setting is inherited | not documented | No — effort only with a pinned model | https://zcode.z.ai/en/docs/subagents | stated, re-fetched; per-call not found |
| Codex | `model` in TOML; `[agents]` defaults | `model_reasoning_effort` | Yes: "request a specific model or reasoning effort in your prompt" | No | https://developers.openai.com/codex/subagents/ | x2-stated |
| Gemini CLI | `model` (specific or `inherit`) | none in the schema table | not found | No | https://github.com/google-gemini/gemini-cli/blob/main/docs/core/subagents.md | x2-stated |

Read strictly as *relative* (no concrete ID in the def), OpenCode, Kilo, zcode,
Codex and Gemini CLI cannot express "one step up"; Claude Code's family aliases
are semi-relative and agy's `pro` is a ceiling. Only omp (`@slow`) and Droid
(`complexity: heavy`) can name a step up without an ID, and on Droid only at the
spawn call (x2's finding; the Droid half re-verified). This is why the tier
file's "(step, effort) → tier" question is not Droid's alone (§ 4, candidate 2).

---

## 7. Generator gaps (not done in this pass)

**`tools/omp-defs.py`** (`render()` at
`/Users/lnmtan/Projects/others/SpecDevKit/tools/omp-defs.py:126-138`) [local]

| Gap today | What it would need |
|---|---|
| `effort` survives only as exactly `low` (`:136`); `medium`, `high`, `max`, `xhigh` are parsed and dropped — a no-op line that reads like a decision | an explicit map `{"low": "low", "medium": "medium", "high": "high"}` and a **refusal** (`sys.exit`, like the tool's other refusals) on any value outside it, so a typo or a new level can never be a silent no-op. All three tokens are in omp's selector-suffix vocabulary, which is wider than them (`off` … `inherit`) [stated, models.md, re-fetched 2026-12-01]; the frontmatter field's own token list is not enumerated in the docs [unverified] |
| any non-`inherit` model renders `@smol` (`:129-130`; the guard is `model and model != "inherit"`, so an empty `model:` is omitted too, and the comparison is case- and quote-sensitive — `opus`, `Sonnet`, `"sonnet"`, `Inherit` all render `@smol` [verifier #1]) — `sonnet`, `opus`, `haiku`, a provider id, all the same; a step-up written as `opus` becomes a step **down**, silently | an allow-list, not a catch-all: `inherit` → omit, `sonnet` → `@smol`, the kit's step-up marker → `@slow`, anything else → refuse. The marker itself does not exist in the kit's brief grammar today (the rubric's model-id guard penalises `opus`/`haiku`/ids — G6/A3, `tools/grade.py:70-77`, `sonnet` exempt; it is the rubric that guards frontmatter, not an ADR — verifier #2), so defining it is a kit ADR, not a generator tweak |
| docstring `:27-37` states the collapse as the contract | rewrite to the new contract |
| `tools/tests/test_omp_defs.py::ModelTierTests::test_thinking_level_unaffected_by_model_tier` pins "no archetype carries `effort:`"; `staged_archetypes` stages only the trio's briefs | rewrite to the new decision; add medium / high / unknown cases; a test that `model: opus` is refused, not rendered `@smol`; stage all seven skills so a tiered or effort brief anywhere is seen (x1 §2) |

**`tools/agent-defs.py`** (`render_droid` at `:163-173`, `render_opencode` `:154-160`,
`render_kilo` `:176-182`) [local]

| Gap today | What it would need |
|---|---|
| `render_droid` forces `model: inherit` and never renders `effort` | **Nothing in the def** — and that is correct, not a gap: a def-level `reasoningEffort` is "Ignored when `model` is `inherit`" [stated], takes only `low`/`medium`/`high` (no `max`) [stated], and needs a pinned model, which for BYOK is the machine-specific `custom:` ID — not shippable. No documented def field carries a default tier either (the field table lists exactly `name`, `description`, `model`, `reasoningEffort`, `tools`, `mcpServers`), so there is nothing a generator could emit [unverified that an undocumented key would be honoured]. The gap is elsewhere: the kit has **no surface that tells the orchestrator what `complexity` to pass**. The carriers x1 names — a payload line (the `Model:` precedent, spec-design D-068) or the recreated `references/` tier file (spec-design D-017's slot, empty since `1949401`) — are both kit decisions under C-05, and § 4 prices them per skill |
| `render_opencode` / `render_kilo` never reference `model` or `effort` | a provider-qualified ID from the brief (a new field or a mapping table) before any step can be emitted — as `#variant` on opencode, as a pass-through option on Kilo (documented by example for OpenAI only) [x2-stated] |
| `tools/tests/test_agent_defs.py::OpencodeDefsTests` has no model assertion at all; `DroidDefsTests::test_names_valid_and_model_inherits` pins `model: inherit` | a model assertion for opencode; the Droid pin stays as long as the def carries no model |
| both parsers read exactly `model`, `tools`, `effort` (`omp-defs.py:113-115`, `agent-defs.py:138-140`) and drop every other key, `disallowedTools` included | learn any new marker in **both** parsers, or it is dropped silently; teach `tools/grade.py HARDCODED_MODEL` to exempt it, or it is penalised |

The boundary, kept honest: which tier a role gets is the kit's decision (an ADR);
which model and effort a tier means is the owner's `subagentModelSettings`;
the harness's limit is that only three (model, effort) pairs exist and only the
spawn call can name one.

---

## 8. Corrections to the kit's recorded assumptions

For awareness only. Each is labelled **external, not verified in-repo** — nothing
here enters HARNESS-FACTS.md without the kit's own evidence (its "Adding a row"
rule).

1. **zcode agent defs.** The kit says "ZCode: no kit agent type is registered —
   sync.sh installs no `agents/` for it and its roles run through the
   harness-neutral fallback spawn" (HARNESS-FACTS.md:73; spec-design D-047) · the
   harness docs now say subagent definitions live under `~/.zcode/agents/` and
   `<project>/.zcode/agents/` (Markdown + frontmatter, Settings → Subagents), with
   `model` / `thoughtLevel` — "`thoughtLevel` only applies when `model` is set" —
   and built-in `general-purpose` and `Explore` that "support model and
   reasoning-effort overrides"; "camelCase, case-sensitive; unknown fields are
   silently ignored" (https://zcode.z.ai/en/docs/subagents, re-fetched) · external,
   not verified in-repo. The kit's statement about what *it* installs stays true;
   what changed is the premise: registering zcode defs is now a kit decision, not a
   harness limit.
2. **The missing `references/droid-modes.md`.** The kit says "The Droid adaptation
   lives in `references/droid-modes.md`, not SKILL.md" (HARNESS-FACTS.md:36 and
   :65; spec-design D-017's Decision, `017-droid-spec-mission-modes.md:16-17`) ·
   the file does not exist — **confirmed**: `skills/spec-design/references/`
   holds `constitution.md` and `sizing.md` only; `git log --diff-filter=D` shows
   it deleted in `1949401` (the spec-to-prod split) at its old path
   `skills/spec-to-prod/references/droid-modes.md` — never at the spec-design
   path; `mission-brief.md`, which spec-design D-017 names beside it, is equally
   absent; the three citations are the only hits in the repo [verifier #7;
   in-repo] · the
   harness docs now say the Droid adaptation that bears on models is the
   `/settings` → Subagents tier table plus the Task call's `complexity`
   (https://docs.factory.com/droid-cli/settings.md § Subagent model settings;
   https://docs.factory.com/harness/subagents.md § Model selection; fetched
   2026-12-01) · external, not verified in-repo. spec-design D-017's "Task
   `complexity` as the model tier" is confirmed; its value set is `light` /
   `medium` / `heavy`; "the D-016 cheap tier maps to `light`"
   (`017-droid-spec-mission-modes.md:21-23`) remains the kit's only surviving
   mapping sentence — and mapping (b′) diverges from it (§ 3, § 4: a new ADR,
   never an edit).
3. **Claude Code's documented `effort:` values.** The kit records nothing about
   what an `effort:` line does on Claude Code (x1 §1.4 item 6 UNVERIFIED; x3 gap
   9; no HARNESS-FACTS row) · the harness docs now say frontmatter `effort` is
   "`low`, `medium`, `high`, `xhigh`, `max`; available levels depend on the model.
   Overrides the session effort level, but not the `CLAUDE_CODE_EFFORT_LEVEL`
   environment variable" (https://code.claude.com/docs/en/sub-agents#supported-frontmatter-fields,
   re-fetched); a per-invocation `effort` parameter exists from Claude Code ≥
   v2.1.292 ("The per-invocation parameter requires Claude Code v2.1.292 or
   later" — read by the verifier 2026-12-01, #17; the first draft's fetch had cut
   that part of the page) · external, not verified in-repo. The kit's Claude defs
   are byte-copies of the briefs (`tools/sync.sh:1127-1146`), so a brief
   `effort:` line would carry as-is.
4. **Droid's tier settings.** The kit says "model steps ride the Task call's
   `complexity` argument" (spec-design D-015:17-19; HARNESS-FACTS.md:36;
   `tools/agent-defs.py:26-29`; README:334-335) · the harness docs now say:
   `complexity` does nothing until the user configures `subagentModelSettings`
   (the three `*Model` keys default to `inherit`, the session's model and
   effort; the three `*ReasoningEffort` keys to "Parent/model default"); the
   routing is per tier — three (model, effort) pairs — never per role; `worker`
   defaults to `medium` and `explorer` to `light` when `complexity` is omitted; a
   routed tier with no explicit effort "preserves the parent's active effort when
   it uses the same model"; def-level `reasoningEffort` is ignored with `model:
   inherit`; no `complexity` key is documented in droid frontmatter (the field
   table lists exactly `name`, `description`, `model`, `reasoningEffort`,
   `tools`, `mcpServers`; how an unknown key is treated is not documented)
   (https://docs.factory.com/droid-cli/settings.md;
   https://docs.factory.com/harness/subagents.md; fetched 2026-12-01) · external,
   not verified in-repo. The kit's rule is the right lever, with the two caveats
   it does not carry today. Also confirmed externally, no correction needed: "a
   subagent cannot spawn its own subagents (the `Task` tool is not available to
   it)" and the Spec Mode read-only clamp (spec-design D-017's two empirical
   facts; the page says "restricted to read-only operations and low-risk shell
   commands; file edits and file creation are disabled"). One more the kit does
   not record: Droid's `/droids` → "Import from Claude Code" maps `sonnet`,
   `haiku`, `opus` to "the first available model in that family (unmatched names
   fall back to `inherit`)" — on a GLM-only machine the kit's `model: sonnet`
   would import as `inherit`.
5. **A bare `D-###` is ambiguous in this kit** (in-repo, for whoever writes the
   memo's recommendations up). spec-build's D-060 is "skill keeps the happy path"
   — "No decision numbers in instructions" (`060-skill-keeps-the-happy-path.md:25-29`,
   mirrored verbatim in spec-review D-030); spec-design's D-060 is "headless
   execute amends the run contract" and has no such rule. Likewise "Droid defs
   never pin models" is spec-design D-015:17-19, while spec-design D-017:21-23
   states only the mapping. And the ledger's field set is closed by code —
   `specstate.ledger_row` raises on a field outside `LEDGER_FIELDS`
   (`skills/spec-design/scripts/specstate.py:796-802`) — not by an ADR sentence:
   spec-design D-075 and spec-build D-055 only enumerate the fields, and
   `tools-reported` was added after spec-design D-075 by spec-design D-076
   [verifier #8f, #8g].

---

## 9. Not found / unverified

1. Whether `subagentModelSettings.*Model` accepts the `custom:` IDs — inferred
   (the docs say "Any available model ID"); the probe in § 5, call 1 (Check 1).
2. The effort levels and default of the owner's three custom entries — **inferred**:
   glm-5.3's set (`low` / `high` / `max`, default `max`) is stated by Zhipu and by
   Droid's catalog; glm-5.3-flash's set (default `high`) rests on Droid's catalog
   alone (a GET of its Zhipu page matched no effort line); glm-5.4's set is on no
   page the Wave 2b author could read and is borrowed through `baseModelId: glm-5.3`
   under the BYOK matching rule, as wave 1 quotes it. The session default on
   glm-5.4 being `max` is therefore inferred.
3. What `medium` clamps to on a model offering only `low` / `high` / `max` — not
   found. Avoided by never writing `medium` in these settings.
4. How Droid puts a reasoning level on the wire for a
   `generic-chat-completion-api` provider — not documented in the fetched pages.
5. Where Droid displays or stores a subagent's resolved model and **reasoning
   effort** — **unverified**. The `session_id` is stated to be returned; the TUI
   location, the on-disk session path, and whether the record carries the effort
   at all are not established. The probe's step 0 exists to find it; its effort
   half (call 2) may be unverifiable today.
6. A `complexity` key in droid frontmatter — not documented; the settings page
   says "Custom droids and the Task tool can request a specific tier" but names no
   frontmatter field for it, and how an unknown frontmatter key is treated
   (ignored or rejected) is not documented either. So is the claim that a custom
   droid with no `complexity` gets no tier — inferred from the stated resolution
   order and the fallback rule, found nowhere in so many words.
7. Thinking-token volume by effort level on GLM (what `low` saves versus `high`
   versus `max` at the same per-token rate) — not fetched; no data. This is the
   unmeasured price both ways: of (b′)'s 14 `standard / high` units at `high`
   rather than `max`, and of (b)'s `max` everywhere.
8. GLM-5.3-Flash's parameter count and its capability relative to 5.4 — not stated
   in the fetched pages, so Factory's "below 30 billion parameters" warning cannot
   be applied to it by the number. Whether 5.3 is weaker than 5.4 — not stated.
9. Whether a project-level `settings.local.json` is honoured for
   `subagentModelSettings` specifically — stated for local overrides generally,
   not shown for this key.
10. Whether `explorer` carries a full brief in its prompt without degrading — its
    system prompt is the built-in one ("A subagent's system prompt is built from
    its own role"), and the kit's fallback spawn assumes the brief is the system
    prompt (spec-design D-007). Behavioural; not documented.
11. Whether a resumed subagent's model and effort are re-resolved from the current
    tier table — stated for autonomy only.
12. The orchestrator session's own effort on the owner's machine today — no
    top-level `reasoningEffort` [local], so the model default applies; which value
    Droid 1.24.0 actually resolves is not read.
13. Codex, Kilo and Gemini CLI rows in § 6 — x2-stated, not re-fetched by anyone in
    wave 2 or 3; OpenCode's `subagent` tool parameters and Antigravity's
    `invoke_subagent` parameters — not re-fetched. Re-fetched 2026-12-01 (by the
    first draft or the verifier): both Factory pages, Claude Code (including the
    per-invocation `effort` sentence), omp's task-agent-discovery and models pages,
    OpenCode's agents page, Antigravity's subagents page, zcode.
14. Whether the fetched Droid docs match Droid 1.24.0 [local version] — the pages
    carry no version in the fetch; the local `droid exec --help` was read by x2
    and again by the verifier (2026-12-01), and where both were read the local
    help agreed with the docs.
15. Not evaluated, out of this assignment's scope: the Droid tool-id mapping in
    `render_droid` (`bash` → `Execute`) against the tool names agents self-report
    on Droid; `droid exec`'s "it can exit without them if a subagent stalls" for
    headless kit runs.
16. Whether a generated droid def could carry a default tier — no documented
    field; nothing was tested (§ 4, candidate 4). Unverified by construction
    until Factory documents one.
17. The BYOK page at its `docs.factory.com` path — not re-fetched; cited as wave 1
    found it, so the derivation rule for `custom:` ids and the "first available
    model in that family" import mapping are quoted from that fetch.
18. spec-review's seven roles are scored from wave 1's report under the
    orchestrator's rulings and agree with the matrix's †R-10 … †R-13 cells as
    regenerated at 17:00; they are not called final here — the matrix critique
    (`wave3/matrix-critique.md`) may still move them. The scout's cell differs
    between the two sources (`standard / medium` in the report, `economy / medium`
    under †R-12); the tier is medium either way.
19. **The seven census-gap units — scored by wave 2d
    (`/tmp/sdk-model-effort/wave3/census-gaps.md`), not yet in the matrix.**
    Their cells are read from that file's summary (quality-first column); four
    carry confidence medium, three low. Four facts the census itself marks "not
    established" touch them: whether a per-lens triage runs in fast mode; who
    triages or confirms a `fix-review` finding before the next fixer round;
    whether spec-build's light form replaces the full `/spec-review branch` run
    or the auditor's spawn; and which diff file the light-form lenses read. None
    of the seven is `economy` or effort `low`, so none is light under (b′) and
    only an `economy` one would differ under (a).
20. Whether a lower reasoning effort eases `model_rate_limited`, or whether the
    first-hand failures were a concurrency cap — not established; the evidence is
    consistent with both, and only the second would be untouched by any tier
    setting.
21. Whether Droid can pin a session's reasoning effort per skill or per command
    — not shown in the fetched pages; today the levers are the one top-level
    `reasoningEffort` key, the `-r` flag and `/model`.
22. Whether a fix-round-4 payload can share a build wave with other round-4
    payloads, and how many — the kit caps retries and rounds per task, not
    round-4 payloads per wave; no recorded run measures it.
23. The kit's "No test pins the `references/` directory's contents" — the Wave
    2b author's own grep over `**/tests/**`; not re-read by the verifier or in
    2b′′.
