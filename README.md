# SpecDevKit

Spec-driven development as a skill suite: eight installable agent
skills that carry a software idea through the whole lifecycle on any
supported coding agent — from "should we build this?" to a
pressure-tested spec, a built and proven implementation, a merged PR,
and a tagged release. You drive with eight slash commands; behind each
one the agent spawns role agents (the five spec archetypes — analyst ·
architect · tester · developer · auditor — plus panelist and researcher
for discovery, the seven code-review roles, integrator and
release-manager for the outward phases, and the nine spec-factory
roles: 25 roles in total) that produce
a grounded, execution-ready doc set per
feature under `specs/<name>/` — ONE file by default (`Tier: tiny`,
D-037) or the full five-file docset (`spec.md`, `plan.md`, `task.md`
(the status holder), `tech-spec.md` — its § Code state the code-state
evidence — and `test.md`) — with FR/NFR → task → test traceability, an
approval freeze, durable tick/delivery evidence, and an
implementation-diff review. Every artifact is mechanically verified by
`scripts/check.py` and scheduled by a **dynamic state graph**
(`scripts/graph.py`), not a fixed stage ladder.

This repo — published on GitHub as **SpecDevKit**
(`tanlnm512/SpecDevKit`) — is a **skillset**, not a single-skill package:
every skill lives at `skills/<name>/`, and one shared, harness-neutral
install pipeline (`tools/sync.sh`) installs every skill it finds there
to every supported coding-agent harness in one pass. § Adding a skill
to this repo below is the contract any further one follows.

The single organizing rule: **the doc state under `specs/<name>/` is the
only state.** Every node's readiness is derived from it; no session log
or step ledger is consulted.

## The eight skills — one command each

| Phase | Command | What it does |
|---|---|---|
| discover | `/spec-discover` *(optional)* | five-stage idea pressure-test — one clarifying question, an evidence pack (researcher) and three-lens panel (Visionary / Cynic / Minimalist), a trade-off matrix, socratic refinement → an idea brief at `brainstorms/<name>.md` |
| define | `/spec-define <name>` | requirements intake — probes the repo, grills the user until the question frontier is empty, lands a validated `intent.md` (a bug takes the bugfix deltas) |
| design | `/spec-design <spec>` | gated authoring — drafts spec.md from the intent, then tech ∥ qa → plan → tasks → verify, stopping at the human approve gate |
| build | `/spec-build <spec>` | implementation — developer waves over the open tasks, then the ONE delivery pass: proofs + regression, review instruments, ticks with proof notes, the two commits |
| review | `/spec-review` | portable three-stage code review — a diff, a PR, a branch, or the whole repo: the repo's own checks as a mechanical gate, specialist lenses with independent confirmation, synthesis + merge recommendation; any time, no spec required |
| ship | `/spec-ship <spec>` | integration — push, a PR drafted from the spec's records, CI read, review comments → fix-round evidence, re-pointing the delivery record after a squash-merge; never force-pushes or merges |
| release | `/spec-release [version]` | release — collects delivered specs since the last tag, proposes the version bump, writes changelog + notes from recorded facts, cuts (commit + tag) and publishes on a second yes, runs the post-release checklist; never deploys |
| factory | `/spec-factory [discover\|spec\|build\|review\|validate\|status\|next] <name>` | one skill, five doc-state stations (discover → spec → build → review → validate): grills the idea into intent.md, writes a Spec Contract, builds it in file-disjoint builder waves, sends the diff to expertise reviewers (code, security, UX, UI) with up to 3 attempts and a same-signature breaker, then gates and a validator verdict before the human commit gate |

Every outward action (push, PR, tag, publish) waits for your explicit
yes to the exact plan the skill printed first. Deploy stays with
humans/CI — the kit never deploys.

## Quick start

Install one of the two ways (details in § Install as a plugin / §
Install (manual, vendored copy)):

```shell
# Claude Code — plugin marketplace, no checkout needed
/plugin marketplace add tanlnm512/SpecDevKit
/plugin install spec-define@spec-dev-kit    # repeat per skill you want

# or — one checkout, every skill, every harness on this machine
git clone https://github.com/tanlnm512/SpecDevKit && cd SpecDevKit
bash tools/sync.sh
```

Then walk one feature through (each command reads the doc state, so
you can stop after any step and resume later):

```text
/spec-discover payment-retries    # optional — pressure-test the idea first
/spec-define payment-retries      # grills you → specs/payment-retries/intent.md
/spec-design payment-retries      # authoring waves → approve gate → you approve, freeze
/spec-build payment-retries       # developer waves → delivery pass → done, one verified commit
/spec-review                      # anytime — review the change it produced
/spec-ship payment-retries        # push + PR, CI, review comments
/spec-release                     # collect, version, changelog, tag, publish
```

The authoring playbook and the workflow graph's node table live in
`skills/spec-design/SKILL.md`.

## How the workflow works

Scheduling is a frontier computation over a graph of fourteen nodes
(six role-spawn nodes — intent, research, tech, plan, qa, tasks — plus
eight orchestrator/mechanical/human nodes: spec, clarify,
research-gate, execute, verify, approve, tick-commit, archive; at
`Tier: tiny` the four authoring nodes and the research pair are SKIPPED
and the spec's own § Tasks drive execute — D-037):

1. **Compute the frontier** — `python3 scripts/graph.py specs/<name>`
   prints every node's state (`done` / `READY` / `blocked(reason)` /
   `gate:undetermined` / `SKIPPED`) with reasons, derived from doc state
   alone.
2. **Run the ready frontier as one wave** — every ready agent node
   spawns in a single message (architect tech ∥ the tester, then
   architect plan, then architect tasks once test.md exists, then
   developer batches; the research analyst runs out-of-band).
   Each agent writes its artifact to disk and returns only a short
   digest.
3. **Recompute and repeat** until the graph completes (archive).

Loop edges are first-class: the clarify loop (open `NEEDS CLARIFICATION`
markers hold the spec), fix rounds capped at 4 per task — four rounds
spawn, the fifth failure stops (`(fix n/5)` open in
task.md, `(fixed n/5)` once the round lands, `(fix 5/5)` the stop marker), re-briefs on gap digests, and converge (Code state staleness →
delta re-ground → `audit.py converge` → appended tasks re-enter execute).

**Human gates are never auto-satisfied** — by any script: clarify, the
research run/skip gate (an orchestrator judgment), user approval
(spec.md `Status: approved`), and tick-commit. `graph.py --run` pauses
with `AWAITING HUMAN: <node>` at each and waits (the research gate is
the orchestrator's: `AWAITING ORCHESTRATOR`); the auto-trigger loop
runs only the mechanical verify node (check.py) itself and hands agent
waves to a configurable `--runner`.

**The freeze is the approval** (D-050, D-051, D-052) — and since
D-071 an approval is a signature: a spec with `Status: approved` and
no signed `approvals/approval.md` (`freeze.py --approve`, which the
owner runs in their own terminal, typing the confirmation it asks for,
with an SSH key listed in the machine approver list
`~/.config/spec-dev-kit/approvers` — in CI, in the list on the remote
default branch) fails `check.py` and `/spec-build` refuses it, at
both tiers. Full tier also needs `approvals/review.md` — the orchestrator's
record of the contract review, bound to the docset fingerprint, so a
repair after the review forces a re-review. A tiny spec's freeze
covers its § Tasks list: status markers move, tasks and requirements
do not. Each execute wave is file-disjoint:
the engine admits tasks whose files overlap nothing already admitted
and prints `deferred: T### (<why>)` for the rest.

One proof-and-delivery pass runs per plan, after every task is
implemented: proofs, regression, and the review instruments (scope
diff, cleanliness sweep, DoD scorecard, implementation-diff auditor)
feed the ticks' proof notes — then the implementation commit C1 and
delivery record C2. Nothing is committed before it.

Right-sizing is explicit at two axes: the CONTRACT tier (`Tier: tiny`
— one file with § Tasks inside, the scaffold default; `full` — the
five-file docset; `migrate.py grow` promotes between them with ids
preserved — D-037) and the effort tier (standard merges the design
wave; large/high-risk changes add threat modeling, rollback design,
and both auditor modes). Every full-tier spec triages the six NFR
families; a `**Type**` header names the work type at either tier.

## Harness support

| Harness | Skills | Agent defs | Entry |
|---------|--------|-----------|-------|
| Claude Code | plugin / sync | `~/.claude/agents/` as-is (frontmatter-enforced) | the eight `/spec-*` commands (one per skill); `/spec-build` takes the implement/test/audit/ship verbs; stages inline or via `graph.py --run` |
| omp | native root / marketplace | `~/.omp/agent/agents/` regenerated (omp dialect) | `/skill:spec-discover`, `/skill:spec-define`, `/skill:spec-design`, `/skill:spec-build`, `/skill:spec-review`, `/skill:spec-ship`, `/skill:spec-release`, `/skill:spec-factory` |
| zcode | `~/.agents/skills/` (compatibility root; D-047) / plugin | none — fallback spawn carries briefs in the payload | the eight `/spec-*` commands via `~/.agents/commands/`; stages inline or via `graph.py --run` |
| opencode | `~/.agents/skills/` (compatibility root it scans) | `~/.config/opencode/agents/` regenerated (permission map) | `skill` tool / `@spec-analyst`-style archetype names |
| Factory Droid | `~/.agents/skills/` (personal-compatibility root) | `~/.factory/droids/` regenerated (Task subagent_types) | the eight `/spec-*` commands via `~/.factory/commands` (gated) |
| Kilo | `~/.config/kilo/skills/` (native config-dir scan; D-040) + `~/.agents/skills/` (compatibility root) | `~/.config/kilo/agent/` regenerated (subagent permission map) | the eight `/spec-*` commands via `~/.config/kilo/command/` (gated); stages run inline — no dynamic workflow runtime |
| Antigravity (agy) | this repo as a plugin | committed root `agents/` personas (byte-verbatim) | `agy plugin install` |

ADR-015 records the model: one skill copy at `~/.agents/skills/` feeds
every harness that reads the compatibility root; per-harness work is
confined to agent-def dialects, generated by `tools/omp-defs.py` and
`tools/agent-defs.py` (opencode / droid / kilo / agy), and — where the
harness runs the same frontier loop through the ONE engine,
`graph.py --run` (ADR-035): doc state in, payloads out, a `--runner`
seam per harness, AWAITING HUMAN stops at every judgment gate — no
per-harness workflow dialects exist to install or drift.

## Requirements, platforms, and trust boundaries

One current statement of what this repo needs, where it runs, and what is
safe to run — every claim here tracks a gate: CI proves the
platform list, `tools/sync.sh` proves the harness list.

- **Runtime**: Python ≥ 3.10, stdlib only — nothing to install — plus
  **bash**: every shell entry point (`tools/*.sh`, the skills'
  `scripts/*.sh`, all nine `tests/run.sh` suites) is a bash script. git is
  optional: scope, staleness, and commit behavior degrade to explicit
  `SKIPPED (not a git repo)` notices, never a silent all-clear.
- **Platforms**: macOS — the platform CI exercises (all eight skill
  suites plus the tooling suite, compilation, shell syntax,
  generated-artifact drift, representative docset checks). Linux and Windows are planned for a
  future release; until CI covers them they are unsupported.
- **Harnesses**: exactly the seven [Harness support](#harness-support)
  surfaces — what `tools/sync.sh` populates and SHA-verifies; an absent
  config home is skipped loudly, never created.

**Migrating existing docsets**: docsets authored under the version-1
lifecycle upgrade in place with `skills/spec-build/scripts/migrate.py`:
a dry-run previews the added lifecycle fields, apply is idempotent, and
migration only inserts explicit pending evidence markers — missing
evidence never becomes passed evidence. Archived docsets stay readable
and report a compatibility warning instead.

**Migration**: three changes need a one-time step. (1) A docset whose
Status was `approved`, `active`, or `done` before the approval freeze
existed is re-approved once: from spec-design, `graph.py <spec-dir>
--emit-spawns --repair approve`, spawn the auditor on the payload,
write its findings digest, rulings, and the payload's `Docset
fingerprint` line to `approvals/review.md`, then on the user's yes
`freeze.py <spec-dir> --approve` (a tiny spec needs only the
`--approve`). (2) `(fix n/5)` is an open round: a landed fix written
`(implemented) (fix n/5)` re-opens its task until the marker is
rewritten `(fixed n/5)`. (3) Every plugin was renamed (skills after
SDLC phases, agents after roles — spec-design D-054): marketplace users
install `spec-discover`, `spec-define`, `spec-design`, `spec-build`,
and `spec-review` and uninstall the old `spec-brainstorming`,
`spec-intent`, `spec-shape`, `spec-execute`, and `spec-code-review`;
`tools/sync.sh` sweeps the old skill trees, commands, and agent defs
it installed.

**Safe commands**: read-only on any docset — `check.py` (without
`--fix-burndown`), `graph.py --state-json|--mermaid|--explain`,
`audit.py scope|clean|converge|archived`, `freeze.py --verify`,
`skill-dir.sh`. Everything else writes: `scaffold.sh`, `archive.sh`, `tick.py`, `check.py
--fix-burndown`, `freeze.py --approve` (docsets — the owner's own terminal); `sync.sh`,
`hooks.py` (harness homes under `$HOME` — the guard files, never a
settings file); `plugin-manifest.py`,
`omp-defs.py`, `agent-defs.py` (regenerate committed artifacts);
`graph.py --run|--emit-spawns` (spawn agents, write payloads);
`audit.py proofs --run` and `audit.py dod` execute the commands embedded
in test.md — read them first. Agents themselves never commit: the human
gates (approval, tick-commit) are the only path to a
commit, and push/publish stay human/CI gates.

## Install as a plugin

The fastest path — no local checkout needed. This repo is a plugin
marketplace (`.claude-plugin/marketplace.json` at the repo root) with one
plugin entry per skill; each skill's own directory is a self-contained,
independently installable plugin — its `commands/` and `agents/` already
live inside it, at the locations Claude Code's plugin loader scans by
default.

**Claude Code:**

```shell
/plugin marketplace add tanlnm512/SpecDevKit
/plugin install spec-discover@spec-dev-kit
/plugin install spec-define@spec-dev-kit
/plugin install spec-design@spec-dev-kit
/plugin install spec-build@spec-dev-kit
/plugin install spec-review@spec-dev-kit
/plugin install spec-ship@spec-dev-kit
/plugin install spec-release@spec-dev-kit
/plugin install spec-factory@spec-dev-kit
```

**omp (Oh My Pi)** reads the same `.claude-plugin/marketplace.json` as
its Claude-Code-compatible fallback — no separate `.omp-plugin/` catalog
is published, since the content would be identical:

```
/marketplace add tanlnm512/SpecDevKit
/marketplace install spec-design@spec-dev-kit
```

**zcode** understands the same marketplace.json shape (its own local
plugin state already tracks `anthropics/claude-plugins-official` as a
GitHub-sourced marketplace) — add and install it through zcode's own
plugin/marketplace command.

**Antigravity (agy)** installs the repo itself as a plugin — the root
`plugin.json` marks it, `skills/` carries the skills, and the committed
root `agents/` provides the 25 generated role personas (the five spec
archetypes plus panelist, researcher, the seven code-review roles,
integrator, release-manager, and the nine spec-factory roles):

```shell
agy plugin install /path/to/SpecDevKit   # or the git URL
```

**opencode, Factory Droid, and Kilo** need no install step of their
own: opencode and Droid scan `~/.agents/skills/**/SKILL.md` as a
compatibility root, and Kilo gets BOTH that compatibility copy and
its own native root `~/.config/kilo/skills/` (D-040) — all populated
by `tools/sync.sh`. Their agent defs (`~/.config/opencode/agents/`,
`~/.factory/droids/`, `~/.config/kilo/agent/`) and Kilo's commands are
generated by the same sync run **only when the harness's own config
home exists** — sync never fabricates a harness directory; install the
harness, re-run sync, and the defs appear. Kilo has no dynamic
workflow runtime: stages run inline per each skill's SKILL.md (the
fallback opencode and Droid use too).

This repo is private: the installing machine needs git credentials with
access already configured, as for any private `git clone`.

Each plugin's `agents/` holds roles only — the shared prose they point
at (lens tables, shared protocols) lives in `protocol/`, so Claude
Code's agent-directory scan lists exactly the real roles (D-049).

Regenerate the manifests after adding a skill, bumping a skill's
VERSION, or editing a SKILL.md description (derived, regenerate-only —
never hand-edited, same as `tools/omp-defs.py`'s output):

```bash
python3 tools/plugin-manifest.py
```

## Install (manual, vendored copy)

No dependencies to install — Python ≥ 3.10, stdlib only. `tools/sync.sh`
(repo root) installs **every** skill under `skills/*/` into **every**
supported harness root in one pass, then SHA-verifies the result — edits
always land in `skills/<name>/` first; this script is the only thing
that copies out:

- **Skill directory** — `skills/<name>/` → `~/.claude/skills/<name>/`,
  `~/.agents/skills/<name>/` (zcode reads it there too, D-047), and
  `~/.omp/agent/skills/<name>/` (omp's native, priority-100 root — omp
  sessions load this copy). Project-level equivalents (`.claude/skills/`,
  `.agents/skills/`, `.omp/skills/`) are the same
  shape, one level up, for a project that vendors its own copy instead of
  installing globally. The `~/.claude/skills/` copy omits
  `.claude-plugin/` and `commands/` — with the manifest Claude Code
  would load it as a plugin and list every agent and command a second
  time beside the flat `~/.claude/agents/` and `~/.claude/commands/`
  copies (D-049); `agents/` and `protocol/` stay, since spawn payloads
  read them by path. Every copy omits `tests/` (dev-only). For skills
  that ship `scripts/skill-dir.sh` (`spec-discover`, `spec-review`,
  `spec-ship`, `spec-release`, `spec-factory`), run it from a workspace to print the
  active skill dir — the orchestrator resolves `skill_dir` once per
  session and carries it in every spawn payload.
- **Agent defs** — a skill's `agents/*.md` (every file a role; shared
  prose lives in `protocol/`) → `~/.claude/agents/` as-is, and →
  `~/.omp/agent/agents/` regenerated with omp frontmatter by
  `tools/omp-defs.py` (omp skips `~/.claude/agents`, and its tool
  registry is lowercase, so the Claude frontmatter can't be copied as-is
  — the generator derives omp's `tools:`/`model:`/`thinking-level:` by
  parsing each role's own Claude-side
  `tools:`/`model:`/`model-step:`/`effort:` through the shared
  allow-list (`tools/brief_grammar.py`: `inherit` → omitted, `sonnet` →
  `"@smol"`, `model-step: step-up` → `"@slow"`, `effort:
  low|medium|high` → `thinking-level: <same>`, refusing any off-grammar
  token before any write; no per-role table to maintain when a new
  skill's roles use the same frontmatter shape). zcode currently gets no agent-def install
  step: SKILL.md documents it as having no user-installable agent types,
  so its roles run through the harness-neutral fallback spawn instead
  (frontmatter-stripped brief body + `protocol/shared-protocol.md` verbatim +
  input payload). A skill with no `agents/` dir (a pure-instruction
  skill) skips this step entirely.
- **Optional-harness agent defs** — where `~/.config/opencode/`,
  `~/.factory/`, or `~/.config/kilo/` exists, `tools/agent-defs.py`
  regenerates the same roles through the same brief allow-list
  (`tools/brief_grammar.py`, refusing off-grammar tokens) as opencode
  subagents (a permission map derived from each brief's own `tools:`,
  `model`/`model-step`/`effort` omitted), as Factory droids (Task-tool
  `subagent_type` targets; `model: inherit` always, `model-step:` and
  `effort:` omitted because `reasoningEffort` is ignored under
  `inherit` — model steps and reasoning effort ride the Task
  `complexity` argument instead; see `references/model-steps.md`), and
  as Kilo subagents (`mode: subagent` + the same derived permission
  map, `task` always denied, unknown keys never forwarded — Kilo agents
  take no `tools:` frontmatter of their own). Absent homes are skipped
  loudly, never created.
- **Approval guard (recommended, never registered)** — the same run
  installs a generated PreToolUse guard: `spec-kit-guard.py` and
  `REGISTER.md` under `~/.claude/spec-dev-kit/` and
  `~/.zcode/spec-dev-kit/` (`tools/hooks.py`, the installed
  `freeze.py` path baked in). It
  denies sessions and spawned agents writes to `specs/**/approvals/**`,
  `specs/.approvers` and the machine approver list
  `~/.config/spec-dev-kit/approvers`, a `spec.md` edit that sets
  `Status: approved` while `freeze.py --verify` fails, any shell call
  that runs `freeze.py --approve` (the owner's own-terminal step), and
  — where the harness names the caller — the tester's read of
  `tech-spec.md`, `plan.md`, `task.md` by Read, Grep, Glob or a shell
  command naming them. The kit never edits a harness settings file:
  sync ends with one `recommended:` line per installed guard naming
  the file to paste its `REGISTER.md` into. It is a tripwire; the
  typed confirmation and the SSH signature are the boundary
  (spec-design D-071, D-072, D-073).
- **Droid and Kilo commands** — where `~/.factory/` or
  `~/.config/kilo/` exists, the same sync run installs the routers to
  `~/.factory/commands/` and `~/.config/kilo/command/` (gated on the
  harness home, never fabricated; Kilo reads the `$1`…`$N`/`$ARGUMENTS`
  variables the wrappers already use).
- **The loop engine** — no per-harness workflow dialects ship anymore
  (ADR-035): `graph.py --run` is the one frontier-loop engine, driven
  by any session on any harness through its `--runner` seam; `--dry-run`
  plans a run without executing, `--launch-check` says when automation
  pays.
- **Antigravity personas** — the repo-root `agents/` dir holds the 25
  committed, regenerate-only generated views of the skills' briefs
  (`agy plugin install` copies the repo wholesale); sync.sh
  regenerates and verifies them every run.
- **Commands** — a skill's `commands/<name>.md` router (only if it
  ships one) plus any bare names opted into via its own
  `commands/extra.txt` (ADR-013) — eight commands total, exactly one
  per skill and named for it (spec-design D-048, D-054; spec-build D-033:
  its implement/test/audit/ship ride `/spec-build` as verbs) →
  `~/.agents/commands/`, `~/.claude/commands/`,
  `~/.zcode/commands/` (omp needs none — `/skill:<name>`
  auto-registers); a foreign file at a destination is refused, not
  clobbered (per-root provenance ledger).

## Usage

Two invocation surfaces:

### Lifecycle commands (discover → release)

```text
  DISCOVER        DEFINE          DESIGN          BUILD           SHIP            RELEASE
 ┌───────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
 │ idea,     │──▶│ intent   │──▶│ approved │──▶│ built +  │──▶│ merged   │──▶│ tagged + │
 │ pressure- │   │ validated│   │ docset   │   │ delivered│   │ PR       │   │ published│
 │ tested    │   │          │   │          │   │          │   │          │   │          │
 └───────────┘   └──────────┘   └──────────┘   └──────────┘   └──────────┘   └──────────┘
 /spec-discover  /spec-define   /spec-design   /spec-build     /spec-ship      /spec-release
  (optional)          └─────────────── /spec-review — any git repo, any time ───────────┘
```

`/spec-discover` is the optional stage BEFORE the rest:
five rigid stages — one clarifying question, an evidence pack
(`spec-researcher`) and parallel three-lens panel (Visionary / Cynic /
Minimalist), a trade-off matrix, socratic refinement — ending in an
idea brief at `brainstorms/<name>.md`. It writes nothing under `specs/`; the doc is
pointed at as intent input for `/spec-define <name>`, not parsed.

| Command | Lands on |
|---|---|
| `/spec-define <name>` | intake: analyst + grill until the question frontier is empty, producing a validated `intent.md` (a bug takes the bugfix deltas) |
| `/spec-design <spec>` | the authoring waves: draft spec.md from the intent, then tech ∥ qa → plan → tasks → verify, to the approve gate |
| `/spec-build implement <spec> [T###]` | spec-build's developer waves; nothing ticked or committed |
| `/spec-build test <spec>` | the proof pass: every TC pass condition green + regression gate |
| `/spec-build audit <spec>` | review instruments: scope diff, cleanliness sweep, implementation-diff review, DoD scorecard |
| `/spec-build ship <spec>` | tick with proof notes, implementation commit C1 + delivery-record C2, `Status: done`, archive on request (local commits — the PR is `/spec-ship`) |
| `/spec-ship [preflight\|pr\|checks\|comments\|continue\|status] <spec>` | push + PR from the spec's records, CI read, review comments → fix-round evidence, re-point the record after merge; records `Shipped: PR <url>`; never force-pushes or merges |
| `/spec-release [collect\|notes\|preflight\|cut\|verify\|status] [version]` | releasable delivered specs since the last tag, version bump, changelog + notes from recorded facts, cut (commit + tag, then push + GitHub release on a second yes), `Released:` record, post-release checklist; never deploys |

`/spec-build test`, `audit`, `ship` are three steps of the ONE
delivery pass, never three gates. "Prod" means production-READY
(ADR-014): `/spec-build` ends at a verified single commit; push/PR and
tag/publish are `/spec-ship` and `/spec-release`, each only on the
user's yes to a shown preview; deploy stays a human/CI gate. On omp the
entries are `/skill:spec-discover`, `/skill:spec-define`,
`/skill:spec-design`, `/skill:spec-build`, `/skill:spec-review`,
`/skill:spec-ship`, `/skill:spec-release`, `/skill:spec-factory`.

### Router verbs

`/spec-define`, `/spec-design`, `/spec-build` each take
`<verb> <spec-name>` — single nodes and repair runs (or naturally:
"re-ground the auth spec"):

| Verb | Does |
|---|---|
| `scaffold <name>` | `scripts/scaffold.sh [--tier tiny\|full] <name>` (default tiny — the one-file contract), then draft spec.md with the user (clarify loop: grilling — batched frontier rounds of the draft's gaps) |
| `graph <spec>` | the workflow graph's live picture: `scripts/graph.py specs/<spec>` (`--state-json`, `--mermaid`, `--explain <node>`) |
| `run <spec>` | continue the pipeline from current doc state: `scripts/graph.py specs/<spec> --run --span intent\|shape\|execute\|full` — waves run, `AWAITING HUMAN` at every judgment node; `--runner` template for real spawns, `--dry-run`, `--max-waves N` |
| `resume <spec>` | the same continuation, worked manually per SKILL.md (orchestrator judgment at every step) |
| `research` `tech` `plan` `qa` `tasks` `review` | single-agent runs of one node (repair/refresh; `check.py` after) |
| `check <spec>` | `scripts/check.py specs/<spec>` and triage the output |
| `freeze <spec>` | after an explicit user yes only, in the owner's own terminal: `scripts/freeze.py <spec> --approve` signs and writes the approval hash manifest |
| `converge <spec>` | re-ground (`--repair tech`), then `scripts/audit.py converge specs/<spec> --repo <path>` (`--repo` defaults to the spec dir's grandparent); append a task per NEW GAP/REGRESSED |
| `implement <spec> [T###]` | the execute node: waves of developer agents; nothing commits until the plan-wide delivery pass proves every task |
| `archive <spec>` | after `Status: done`: `scripts/archive.sh <spec>` moves the dir to `specs/archive/<date>-<name>/` and repoints INDEX |

A typical pass: `scaffold` → author spec.md with the user → research
gate → tech ∥ qa → plan → tasks → verify
(`check.py` green) → pre-flight (baseline green) → contract review +
`approvals/review.md` → user approval → `freeze.py --approve` → execute
(developer waves) → delivery pass → ticks → C1 → C2 → `archive`.

### The engine — graph.py --run (one loop, every harness)

The same loop runs through ONE engine on every harness:
`scripts/graph.py specs/<name> --run [--runner '<template>']` — doc
state in, self-contained payloads out, the runner invoked per payload,
recompute, repeat; it **stops `AWAITING HUMAN` at every judgment
gate**. Same graph, same gates: the engine is the mechanical
wave-runner, the session keeps every judgment. The recommended shape
alternates the two — 

| Step | Surface | What happens |
|---|---|---|
| 1 | session — `/spec-define <name>`, then `/spec-design <name>` | intake grills the idea into a validated intent.md; spec-design drafts spec.md from it (clarify loop) and decides the research gate: `skip` → keep the not-applicable marker; `run` → replace research.md with the template and spawn the research analyst out-of-band |
| 2 | engine — `graph.py --run --span shape` | tech ∥ qa → plan → tasks → verify, then **stops `AWAITING HUMAN: approve`** |
| 3 | session | pre-flight (baseline green on the spec's branch), contract review recorded in `approvals/review.md` (full tier), present the docset, get the explicit yes → print `freeze.py --approve` for the owner's own terminal, run `freeze.py --verify` on their return, then `Status: approved` |
| 4 | engine — rerun `--run --span execute` | execute waves hands-off: one developer per runnable task, one automatic re-brief round carrying the failure digest verbatim (D-020); **stops `AWAITING HUMAN: tick-commit`** |
| 5 | session — `/spec-build test/audit/ship` | the delivery-pass steps: proofs + regression, review instruments, then tick + C1/C2 |

Rules of thumb: the loop stops `AWAITING HUMAN` at every judgment
gate — resolve the gate in-session, rerun, and the loop resumes from
doc state (reruns are cheap; the docs are the only state). Authoring
never runs automated: an unauthored spec reports `held` with the
reason. Small specs (≤3 FRs) are usually faster fully in-session; the
engine earns its keep on execute-heavy plans (`--launch-check` says
when). The default `print` runner echoes invocations (`--dry-run`
with payloads written); wire a real runner (a spawn command, a cron
wrapper for post-approve spans — they park at the tick-commit gate by
design) per harness.

## Scripts reference

The shared core ships in every spec-suite skill's `scripts/`
(byte-identical, mastered at `skills/spec-design/scripts/`); the
execute-only machinery ships with spec-build. Run from a workspace
root:

| Script | Purpose |
|---|---|
| `scaffold.sh [--tier tiny\|full] <name> [root]` | create `specs/<name>/` (`tiny`: spec.md only, the default; `full`: the five contract templates), register in INDEX; refuses overwrite, requires kebab-case |
| `check.py <spec-dir>` | the doc-set validator: 5 contract files, FR/NFR→T→TC traceability and TC ownership, parallel-touch overlap, burndown, status-bleed, citation reality, staleness, freeze integrity, constitution; `--code-state-only`, `--intent-only`, `--next-ids`, `--constitution`, `--fix-burndown`, `--checklist`, `--repo <path>` |
| `freeze.py <spec-dir>` | approval freeze: `--approve` writes and signs the approved-doc hash manifest after explicit sign-off, on the owner's own terminal — it asks for `approve <name> <fingerprint>` to be typed, and signs with an SSH key listed in the approver list `~/.config/spec-dev-kit/approvers` (in CI, in the list on the remote default branch; a workspace `specs/.approvers` is never an authority) (existing manifests refuse overwrite; `--approve --force` represents a fresh approval; `approval.md.sig` carries the signature and `**Approved-by**` the signing principal); `--verify` is read-only and refuses an unsigned record that the remote default branch does not carry |
| `index.py <spec-dir>` | render the spec's `specs/INDEX.md` line (status · type · tier · depends on) — the INDEX's only writer; `--all <specs-root>` renders every spec |
| `audit.py <sub> <spec-dir>` | review instruments: `scope` (defaults to the approval-freeze SHA), `clean`, `proofs --run`, `mutate` (mutation testing over the changed files), `coverage` (line-coverage floor over the tasks' intended files), `dod`, `converge`; `archived` (no spec-dir) — every archived plan fully closed |
| `graph.py <spec-dir>` | the workflow engine: frontier report (naming a broken run-ledger row chain — every `mark.py` verb refuses to write while it stands — spec-design D-093, spec-build D-074), `--state-json`, `--mermaid`, `--explain <node>`, `--emit-spawns` (`--wave-dir <dir>` relocates payloads; `--native-agents` names the registered agent type and omits the brief it already carries — a round-4 fix payload keeps the brief and names its model step; every payload carries `- Model step: <economy\|standard\|step-up>` and `- Reasoning effort: <low\|medium\|high>`, recorded as `model_step` / `reasoning_effort` in the run ledger — spec-design D-098, D-099), `--run [--runner] [--dry-run] [--max-waves N] [--wave-width N]` (`--wave-width N` bounds payloads per spawn message, default `5` = `specstate.WAVE_WIDTH`, `0` lifts — spec-design D-102, spec-build D-077; the `--runner` template takes `{prompt_file}`, `{role}`, `{spec_dir}`, `{skill_dir}`, `{model}`, and `{effort}`, substituted verbatim; `{model}` is the brief's model, written `<model>+1` on the fix round that runs a model step, for the runner to resolve — a template without `{model}` stops `AWAITING ORCHESTRATOR` before that round is claimed — spec-design D-087; a headless run lands an open fix round with a close line citing its digest — spec-build D-068; a digest no ledger row vouches for is `unverified` and holds its node, `land` refusing it — spec-design D-092, spec-build D-072), `--span intent\|shape\|execute\|full`, `--isolate worktree` (each implementer payload gets its own detached worktree under `<repo>/.spec-kit/worktrees/`, a snapshot of the main tree; `mark.py land` merges the delta back and refuses while the main tree holds an uncommitted change made since the cut that is neither committed since nor merged by one of this spec's landings, `mark.py release` discards it — spec-build D-058, D-070), `--run --budget-spawns N` / `--budget-minutes N` with `--run` (the run budgets: 30 spawns and 120 minutes by default, counted from the run ledger — spawns per run and per spec, minutes per run — a spent one parks `AWAITING HUMAN: run budget`, and a wave that would spend past a spawn budget parks before it is written; `mark.py claim` takes the same two flags, refuses on the same line, and refuses whole a wave that would spend past one — spec-build D-059, D-069, spec-design D-089) |
| `tick.py` | the atomic task tick with its proof note (spec-build) |
| `migrate.py grow <spec-dir>` | promote a tiny-tier docset to the full five-file contract, ids preserved (spec-build) |
| `archive.sh <name> [root]` | move a `Status: done` spec to `specs/archive/<date>-<name>/`, repoint INDEX |
| `skill-dir.sh` | print the active skill directory (spawn-payload `skill_dir`; ships in `spec-discover`, `spec-review`, `spec-ship`, `spec-release`, `spec-factory`) |

**Non-git honesty**: in a non-git repo, git-derived behavior degrades
loudly — explicit `SKIPPED (not a git repo)` notices from audit.py's
scope/clean, check.py's staleness line, and the commit step — never a
silent false all-clear.

## Adding a skill to this repo

A further skill needs no change to `tools/sync.sh`, `tools/omp-defs.py`,
or `tools/agent-defs.py` — all three discover skills structurally, by
walking `skills/*/`, never by a hardcoded name:

1. `skills/<name>/SKILL.md` — required; its frontmatter (`name`,
   `description`) is what every harness's skill loader reads. This alone
   is enough for a pure-instruction skill.
2. `skills/<name>/agents/*.md` — optional. Ship one file per spawnable
   role: Claude-style frontmatter (`name`, `description`, `model:
   inherit | sonnet`, optional `model-step: step-up` beside `model:
   inherit`, `effort: low | medium | high`, `tools`, optionally
   `disallowedTools`) with the full brief as the body —
   `tools/brief_grammar.py` holds the exact, case-sensitive allow-list
   for `model`, `model-step`, and `effort` (spec-design D-097); pairing
   `model-step: step-up` with `model: sonnet` or using any off-grammar
   token (such as `inherit+1` or `xhigh`) is refused before any write
   by `tools/omp-defs.py` and `tools/agent-defs.py`, which derive the
   omp/opencode/droid/kilo defs and the agy generated views from the
   same frontmatter. For example, a step-up role carries:

   ```yaml
   model: inherit
   model-step: step-up
   effort: high
   ```

   An economy role carries `model: sonnet` and `effort: medium` (never
   `model-step: step-up`). Every spawned payload carries the matching
   harness-neutral header pair `- Model step: <economy|standard|step-up>`
   and `- Reasoning effort: <low|medium|high>` (per-harness handling is
   documented in each skill's `references/model-steps.md`).
   A shared, non-role file (protocol text every role's brief points at,
   e.g. this suite's `protocol/shared-protocol.md`) lives in
   `skills/<name>/protocol/`, never `agents/` — every file in `agents/`
   is installed and registered as an agent. Pick a role-name prefix unique to the skill (`spec-` for
   this suite) — it scopes omp-defs.py's stale-file cleanup in the shared
   `~/.omp/agent/agents/` directory, so regenerating one skill's defs
   never deletes another's.
3. `skills/<name>/commands/<name>.md` — optional: a router command
   (`/<name> <verb> …`) if the skill benefits from one — lives inside
   the skill dir so it stays a self-contained plugin root.
   Any other bare-name command is an
   explicit per-skill opt-in — a `commands/extra.txt` file in the
   skill (one line of space-separated bare names; ADR-013) — because
   generic names land flat in shared global command roots; the
   skill-named router needs no entry.
4. `skills/<name>/tests/` — expected for anything with its own scripts;
   each skill owns and runs its own suite
   (`skills/spec-design/tests/run.sh` is the existing example). Changes
   to the shared install tooling itself are covered separately, by
   `tools/tests/`.
5. Run `tools/sync.sh` from anywhere in the repo — it discovers the new
   `skills/<name>/` automatically and installs it alongside every other
   resident skill.
6. Run `tools/plugin-manifest.py` to (re)generate the new skill's
   `.claude-plugin/plugin.json` and refresh the repo-root marketplace
   catalog so `/plugin install <name>@spec-dev-kit` picks it up too.

## Repository layout

```
.claude-plugin/marketplace.json  # plugin-marketplace catalog, one entry per skill (tools/plugin-manifest.py)
plugin.json                     # Antigravity plugin marker — `agy plugin install <repo>` consumes the repo root
agents/                         # agy personas: 25 generated views (committed, regenerate-only)
LICENSE
skills/
├── spec-define/            # phase 1 — pre-spec intake: analyst + grill → validated intent.md
├── spec-design/             # phase 2 — gated authoring: intent → approved docset; the shared-core MASTER
│   │                       #   (graph.py · check.py · contract.py · digests.py · freeze.py · index.py ·
│   │                       #   specstate.py · telemetry.py), the workflow node table (scripts/contract.py),
│   │                       #   and the workflow diagram live here
│   ├── SKILL.md            # the authoring playbook (workflow graph node table, spawn mechanics, rules)
│   ├── .claude-plugin/plugin.json  # this skill's plugin manifest (tools/plugin-manifest.py)
│   ├── commands/           # the /spec-design router
│   ├── agents/*.md         # archetype briefs = harness defs (frontmatter + body), roles only
│   ├── protocol/           # lenses.md lens table + shared-protocol.md (shared prose the briefs point at)
│   ├── references/         # constitution.md · model-steps.md (byte-identical across the 7 skills that ship it) · sizing.md
│   ├── templates/          # 7 scaffolded doc templates (constitution · plan · spec · spec-tiny · task · tech-spec · test)
│   ├── scripts/            # the shared core (master copy) + scaffold.sh
│   ├── decisions/          # this skill's ADRs — including the moved monolith history and the retirement map (D-002)
│   ├── diagrams/           # workflow graph (.mmd + 1 HTML render)
│   ├── examples/mini-spec/ # green fixture used by the test suite
│   └── tests/ · evals/ · VERSION · CHANGELOG.md
├── spec-build/           # phase 3 — post-approve: developer waves, delivery pass, tick/commit gates;
│   │                       #   light-form review lens twins + protocol/panel-protocol.md;
│   │                       #   the implement/test/audit/ship verbs + execute-only machinery
│   │                       #   (mark.py · tick.py · audit.py · retro.py · gate.sh · archive.sh · migrate.py)
├── spec-review/       # portable three-stage gated code review (7 role briefs, shared oracle, own test suite)
├── spec-ship/         # integration: push, PR from the spec's records, CI, review comments (own test suite)
├── spec-release/      # release: collect, version, changelog + notes, cut, post-release checklist (own test suite)
├── spec-discover/     # five-stage pre-spec brainstorm panel (panelist + researcher briefs, own test suite)
└── spec-factory/      # five doc-state stations (discover → spec → build → review → validate; 9 role briefs, own test suite)
tools/
├── sync.sh                 # shared installer: every skills/<name>/ → every harness root, SHA-verified
├── brief_grammar.py        # shared: exact allow-list for brief frontmatter (model, model-step, effort)
├── parity.py               # shared: regenerates the shared core from the spec-design master into every replica
├── omp-defs.py             # shared: Claude-style agents/*.md frontmatter → omp task-agent frontmatter
├── agent-defs.py           # shared: Claude-style agents/*.md frontmatter → opencode / droid / kilo / agy defs
├── hooks.py                # shared: generates the approval guard (spec-kit-guard.py + REGISTER.md) per Claude-shaped harness; --check verifies an installed root
├── plugin-manifest.py      # shared: generates .claude-plugin/marketplace.json + per-skill plugin.json
├── kit-rules.py            # shared: injects rules/engineering-rules.md and rules/agent-limits.md into carrier briefs
├── drift-check.py          # shared: release-validate generated surfaces against their canonical sources; SKILL.md descriptions against their length budget
├── evals.py                # shared: list/run/validate the skills' standing eval cases, record results, report coverage
├── grade.py                # shared: scores kit briefs, rules, and surfaces against the quality rubric
├── ownership.py            # shared: ownership-plan primitives — classify destinations against the provenance ledger before sync writes
└── tests/                  # suite for the shared tooling itself (bash tests/run.sh)
```

A skill owns everything under its own `skills/<name>/` — including
whether it needs `tools/`-shaped subdirectories of its own (the suite
doesn't: its install tooling is the repo-shared one above).

## Development

Release procedure: [RELEASE.md](RELEASE.md), the ordered gate checklist.

From the repo root:

```bash
bash tools/tests/run.sh                                         # shared install-tooling suite
python3 tools/plugin-manifest.py                                # regenerate plugin/marketplace manifests
claude plugin validate ./skills/spec-design                      # sanity-check a skill's plugin manifest
agy plugin validate .                                          # Antigravity plugin shape (skills + agents)
```

From `skills/spec-design/`:

```bash
bash tests/run.sh                                              # full suite
python3 scripts/check.py examples/mini-spec/specs/mini-spec    # fixture green
python3 scripts/graph.py examples/mini-spec/specs/mini-spec --state-json
```

Normative docs: each skill's `SKILL.md` is its orchestrator entry
point (`spec-design/SKILL.md` carries the workflow graph's node table);
the docset contract lives in `scripts/check.py` and the scaffold
templates; `decisions/` records why (read
`skills/spec-design/decisions/010-graph-dynamic-workflow.md` for the
graph refactor and `002-retirement-of-spec-to-prod.md` for the split's
move map).
