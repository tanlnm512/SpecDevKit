# The run contract (stations, doc state, engine, payloads, digests, records)

The canonical statement of what a spec-factory run IS. SKILL.md
summarizes; this file arbitrates. `stations/*.md` carry the session's
playbook per station, `protocol/` the agent-facing rules, `scripts/`
the engine. Every decision recorded here is derived by the engine
from doc state — never from memory, a session log, or a model's
recollection of what happened.

## The line

One skill, five stations, one loop:

    discover ──▶ spec ──▶ build ──▶ review ──▶ validate ──▶ done
                   ▲         │          │           │
                   └─────────┴──────────┴───────────┘  rework

Doc state under `specs/<name>/` is the only state. Each station is
`done`, `READY`, `blocked(<why>)`, or `AWAITING HUMAN (<gate>)`, and
`scripts/factory.py next <spec>` names the one station to work. A
rerun is cheap: it resumes from the files alone.

## The spec dir

    specs/<name>/
      intent.md            discover's artifact
      spec.md              the contract head: headers, What/Why, FR/NFR
      tech.md              full tier: the design and § Code state
      tasks.md             full tier: the T### list — the status holder
      tests.md             full tier: the TC-### list
      ux.md                optional — screens, states, flows (a UI spec)
      contract.lock.json   the contract fingerprint at approval
      runs/ledger.jsonl    append-only, hash-chained
      runs/review.json     the review loop's record
      runs/validate.json   the validator's recorded verdict
      runs/digests/        every recorded digest, verbatim
      runs/review/         the diff and path list the reviewers read
      runs/.write.lock     the writers' OS lock — kept, never committed
      notes/T###.md        fix-round evidence, append-only

At `Tier: tiny` there is no tech.md, tasks.md, or tests.md: spec.md
carries `## Tasks` (required) and `## Tests` (optional) inline. The
**status holder** is tasks.md at full tier and spec.md at tiny tier.

### Headers (parser-exact)

spec.md opens with a `# ` title and these bold-key lines:

    **Status**: draft        draft | approved | done
    **Type**: feature        feature | bugfix | hotfix | refactor | upgrade
    **Tier**: full           tiny | full
    **Risk**: medium         low | medium | high   (absent reads medium)
    **Surfaces**: ui, api    optional — a subset of ui cli api auth data
                             deps secrets crypto, split by commas or
                             spaces; `none` names no surface
    **Checks**: `make test`  the repo's own check command, or
                             `none — <why>`

intent.md carries `**Baseline**: <version @ sha>` and `**Type**:`; its
open questions are `NEEDS CLARIFICATION` markers. The status holder
records delivery in its own header block:
`**Delivered**: commit @ <sha>` (or `commit @ -` without git).

### Tasks

    - [ ] T001 <verb phrase> (FR-001) (after T000)
      Touches: `src/auth/login.py`, `src/auth/*.py`
      Proves: TC-001, TC-002

Ids are assigned once, never renumbered; a dropped task is struck
(`~~ … ~~`) with the D-### that killed it. Markers follow the id, in
any order, and only the engine's verbs write them: `(in-progress)`,
`(implemented)`, `(blocked)`, `(fix n/3)`, `(fixed n/3)`. The session
writes `[x]` itself, once, at the commit gate. A `(fix n/3)` with no
matching `(fixed n/3)` on the same entry is an **open fix round**. A
task is **settled** when it is `[x]`, struck, or `(implemented)` with
no open fix round and neither `(in-progress)` nor `(blocked)`.
Whatever sits inside an HTML comment (`<!-- … -->`) is prose: the
engine never parses a task or a test case from it.

### Test cases

    ### TC-001 — <name>
    - **Proves**: FR-001
    - **Given** … **When** … **Then** …
    - **Proof**: `<command>`      or `MANUAL — <why>`

The Given/When/Then is business language — no file paths, no symbols.
Every TC id is defined once and has exactly one owning task (its
`Proves:` line); the
`Proof:` command is what the gate runs.

### The fingerprint

`contract.lock.json` freezes the contract, not its status. The
fingerprint is the sha256 over the sorted list of (file name, content
sha256) pairs of the contract files that exist — spec.md, tech.md,
tasks.md, tests.md, ux.md — where the status holder is read with the
run's bookkeeping stripped: every engine marker, the `**Status**:`
and `**Delivered**:` lines, and every ticked checkbox read `[ ]`
(spec.md's `**Status**:` line is stripped whichever tier holds the
tasks). Markers, ticks, `Status`, and `Delivered` therefore never
read as drift — an edited requirement, a moved `Touches:` line, or a
struck task does. `lock` records the fingerprint, `base` (HEAD at
lock time — the diff's base), and the time. It refuses to overwrite
an existing lock; `--relock` re-locks after a user ruling changed the
contract, on the user's explicit yes.

## Stations

| Station | State | Condition (all read from disk) |
|---|---|---|
| `discover` | done | intent.md exists, is filled (no template placeholder survives), holds 0 `NEEDS CLARIFICATION` markers, and carries `**Baseline**:` |
| | otherwise | `AWAITING HUMAN (grill)` — the reason names the first failing criterion |
| `spec` | done | spec.md `Status` is `approved` or `done`, and `contract.lock.json` exists and its fingerprint equals the current one |
| | READY | discover is done, and spec.md is missing, off-vocabulary, or `draft` with `check.py --contract-only` failing (the writer repairs); or `approved` with no lock yet (the session runs `lock`) |
| | blocked | approved, but the lock's fingerprint differs — `contract drift since approval` |
| | AWAITING HUMAN | `Status: draft` and `check.py --contract-only` exits 0 — `(confirm spec)` |
| `build` | done | every task is settled |
| | READY | spec is done and `wave plan` admits at least one task |
| | AWAITING HUMAN | a task carries `(blocked)`, or `(in-progress)` with nothing admitted — the reason names the task |
| `review` | done | build is done, a round is recorded, and the latest round's verdict is `clean` |
| | READY | build is done and no round is recorded — the first round |
| | READY | the latest round's verdict is `incomplete` — the reason names the reviewers still to record |
| | READY | the latest round's verdict is `rework` and the round was not yet sent back — the reason names `review rework --attempt N` |
| | READY | a round was sent back and built, or a validator `REWORK` opened one — the next round |
| | AWAITING HUMAN | the latest round's verdict is `stuck` or `exhausted` — `(review <verdict>)` |
| `validate` | READY | review is done and no verdict is recorded; or `APPROVE` awaits `gate run`; or `REWORK` has a round inside the cap — the reason names the rework |
| | blocked | the gates are red |
| | AWAITING HUMAN | `APPROVE` with the gates green — `(commit)`; `ESCALATE_HUMAN` — `(validator escalated: <reasons>)`; `REWORK` past the cap — `(exhausted)`; or a gate row is SKIPPED and unruled — `(gate <name> skipped)` |
| | done | the status holder records `**Delivered**: commit @ <sha>` |

`next` prints the first station, in line order, that is not `done`.
The first station that is not `READY` stops the line: a station is
never worked while an earlier one waits.

## Build waves

`wave plan` admits candidates in id order. A candidate is an unstruck,
unticked task that is not settled. A candidate whose `(after T###)`
chain names a task that is not yet `(implemented)` or `[x]` waits. An
`(in-progress)` task already holds its place and its paths in the
wave. A task is admitted while the wave holds fewer than
`WAVE_WIDTH` (5) tasks and its path set intersects nothing already
in it. A path set is the union of its `Touches:` entries: a glob
expands against the repo, a directory is every file under it, a plain
path is itself; no `Touches:` line is an empty set that conflicts with
nothing. Entries are also compared as written, so a file no task has
created yet still conflicts: two entries conflict when one is the
other or lies under it, when a literal path matches a glob or is a
directory that can hold a match, or when some path can match both
globs. A glob's `*` and `?` stay within one path segment and `**`
spans segments; brackets alone (`app/[id]/page.tsx`) read as a
literal path.
Everything else prints `deferred: T### (after T### | overlaps T### |
wave full)`, and a `(blocked)` task prints `blocked: T###`.

One builder per task per spawn. A builder on the last review attempt
runs one model step up.

## The review loop

`MAX_ATTEMPTS` is 3 — the `/3` of the fix markers. `runs/review.json`
holds `attempts` — one entry per recorded round, carrying each
reviewer's findings (id, severity, where, rule, what, signature, and
a status of `open` or `rejected`) and a `rework` mark once the round
was sent back — and `awaiting_attempt`, the round a validator `REWORK`
opened ahead of recording it. A round N:

1. `review diff` — the diff file the reviewers read (below).
2. `review plan` — the reviewers the contract and that diff select.
3. One wave of fresh reviewer spawns, at most 5 per message.
4. `review record` per reviewer digest — validated before it is read.
5. `review verdict`:

| Verdict | When | The engine's edge |
|---|---|---|
| `incomplete` | a selected reviewer has no digest in round N | review is READY until every selected reviewer is recorded |
| `clean` | no open BLOCK in round N | validate is READY |
| `rework` | an open BLOCK, and N < MAX_ATTEMPTS | `review rework --attempt N` opens a fix round; build is READY |
| `stuck` | a BLOCK signature of round N was also open in round N−1 | `AWAITING HUMAN (review stuck)` |
| `exhausted` | an open BLOCK at N = MAX_ATTEMPTS | `AWAITING HUMAN (review exhausted)` |

A **signature** is `sha256(path + ":" + rule)[:16]` — the path
without its line, so a moved line does not defeat the breaker. Every
selected reviewer re-runs every round: a fix can open a new door.

`review rework --attempt N` writes `(fix N/3)` on every unstruck task
whose path set covers an open BLOCK path; a BLOCK path no task covers
opens the round on every unstruck task. A round number a target already
carries — the one a validator `REWORK` opened as attempt N before N was
recorded — is never reused: the next number no target carries is
written, so a BLOCK in that round still reaches a builder. With no
unstruck task to open the round on, or the round already open on a
target, the verb refuses (exit 4) and writes nothing. It marks the
round `rework` and voids any recorded validator verdict. The builder
landing the fix reports through `wave done --round N`, the number of
the open `(fix N/3)` marker. `--override` lifts the cap for one round
and is passed only on the user's explicit yes.

At a human stop the user rules:

- `review resolve --finding F-<…> --status rejected --why "<text>"`
  withdraws a finding; the verdict recomputes from what stays open.
- After a hand fix, the session records the same round again on the
  user's say-so — the ledger keeps every earlier record.
- `review rework --attempt N --override` sends the builders once more.

### Reviewer selection

| Reviewer | Runs when | Reason printed |
|---|---|---|
| `code` | always | `always` |
| `security` | a surface in auth api data deps secrets crypto, or a changed path matches SECURITY_PATH_PATTERNS | `surface: <name>` or `path: <path>` |
| `ux` | a surface in ui cli api, or a changed path matches UX_PATH_PATTERNS | `surface: <name>` or `path: <path>` |
| `ui` | the surface ui, or a changed path matches UI_PATH_PATTERNS | `surface: ui` or `path: <path>` |
| all four | `Risk: high` | `risk: high` on each |

Order is always code, security, ux, ui. A contract with no surfaces
and no changed paths selects `code` alone — never an empty panel. A
`.md` path selects nothing. The tables live in `scripts/contract.py`:

    SECURITY_PATH_PATTERNS  (^|/)(auth|login|session|credential|secret|
                            token)s?/ · migrat · permission · (^|/)\.env
                            · Dockerfile · requirements.*\.txt$
                            · pyproject\.toml$ · (package(-lock)?\.json|
                            yarn\.lock|pnpm-lock\.yaml|Cargo\.(toml|lock)|
                            go\.(mod|sum)|Gemfile(\.lock)?)$
    UX_PATH_PATTERNS        (^|/)(templates?|pages?|routes?|i18n|locales?|
                            copy|commands?|cli)/ ·
                            \.(html|handlebars|hbs|jinja|liquid)$
    UI_PATH_PATTERNS        \.(css|scss|sass|less|styl|jsx|tsx|vue|svelte)$
                            · (^|/)(components?|ui|styles?|stylesheets?|
                            themes?|tokens|assets?|design)/

### The diff

Nothing is committed before the commit gate, so the diff is the base
against the working tree: `git diff <base>` plus every untracked file
in full, each under an `=== untracked: <path> ===` heading, written to
`runs/review/diff.patch`; `runs/review/paths.txt` lists the changed
paths. The base is `--base R`, else the commit `contract.lock.json`
recorded. The spec's own directory is never part of the diff: the
contract is what the change is read against, not the change. Without
git, or when the base does not resolve:
`SKIPPED (not a git repo | base unresolvable)` — the reviewers then
read the files the tasks' `Touches:` lines name, and the ask says so.

## Validate

The session runs `gate run` first; the validator judges what no gate
can — the diff against the contract (over-build, drift, a missing FR),
whether each finding was honestly resolved, and every builder
deviation. Its verdict is recorded with `validate record`.

| Verdict | State |
|---|---|
| `APPROVE` | `AWAITING HUMAN (commit)` when the gates are green |
| `ESCALATE_HUMAN` | `AWAITING HUMAN (validator escalated: <reasons>)` |
| `REWORK` | the session runs `review rework --attempt N+1`; past the cap, `AWAITING HUMAN (exhausted)` |

### Gates (`gate run`, in this order)

| Gate | PASS | FAIL | SKIPPED |
|---|---|---|---|
| `contract` | `check.py <spec>` exits 0 | otherwise | never |
| `lock` | the fingerprint equals the lock | drift | never |
| `checks` | the `**Checks**:` command exits 0 from the repo root | otherwise, or it runs past `GATE_COMMAND_TIMEOUT_S` (1800 s) | `none — <why>` recorded in the contract |
| `proofs` | every TC's `Proof:` command exits 0 | any exits non-zero or runs past the timeout | a `MANUAL` TC |

The gates are green when no row is FAIL and no row is SKIPPED. A
SKIPPED row becomes RULED when the user rules it —
`gate rule --gate <name> --ruling "<text>"` — and then does not
block. Only a SKIPPED row of the current run is rulable: a FAIL, a
PASS, or a gate with no current run is refused. A ruling covers the
skip it was given for, so a later run keeps the row RULED only while
the gate skips for the same reason. The session reads every command
the docset embeds before it runs one. Each run and each ruling is a
`gate` row in the ledger; the station reads the latest run with its
rulings applied. A run followed by a `wave`, `review`, or `lock` row
is stale — the gates never saw that work — and counts as no run.

## Human gates

Never auto-satisfied — by any script, on any harness:

- **discover** — every grill round; an unanswered round is a hard stop.
- **spec** — the confirm: on the user's explicit yes the session sets
  `Status: approved`, then runs `lock`.
- **commit** — validate: the delivery summary (gate table, findings
  and their resolutions, deviations, files changed), then the user's
  yes: the session ticks every task `[x]`, sets `Status: done`, makes
  the one commit, and records `Delivered`.
- **escalations** — a `blocked` task, `stuck`, `exhausted`, an
  escalated validator, contract drift, a SKIPPED gate row: each parks
  the line until the user rules.

Agents never commit or push.

## Roles

Every brief under `agents/` is one role, with the kit's brief grammar:
`model: inherit | sonnet`, optional `model-step: step-up` beside
`model: inherit`, `effort: low | medium | high`, `tools`,
`disallowedTools`.

| Brief | model | model-step | effort | tools | Writes |
|---|---|---|---|---|---|
| `factory-researcher` | sonnet | — | medium | Read, Grep, Glob, WebSearch, WebFetch | nothing |
| `factory-spec-writer` | inherit | — | high | Read, Grep, Glob, Bash, Write, Edit, WebSearch, WebFetch | the contract files |
| `factory-test-writer` | inherit | — | high | Read, Grep, Glob, Bash, Write, Edit, Skill | tests.md (or `## Tests`) only |
| `factory-builder` | inherit | — | high | Read, Grep, Glob, Bash, Write, Edit | its task's code and tests |
| `factory-reviewer-code` | inherit | step-up | high | Read, Grep, Glob | nothing |
| `factory-reviewer-security` | inherit | step-up | high | Read, Grep, Glob | nothing |
| `factory-reviewer-ux` | inherit | — | high | Read, Grep, Glob | nothing |
| `factory-reviewer-ui` | inherit | — | high | Read, Grep, Glob | nothing |
| `factory-validator` | inherit | step-up | high | Read, Grep, Glob | nothing |

`inherit` is the `standard` step, `sonnet` the `economy` step, and
`model-step: step-up` one step above the session model
(`references/model-assignment.md`). No role spawns another; the
test-writer is blind to tech.md and tasks.md; the builder carries
`rules/engineering-rules.md` and its budgets through
`tools/kit-rules.py` — the one role that writes product code.

At full tier the contract is authored in three passes: spec.md and
ux.md by the spec-writer; then, in one wave, tech.md by the
spec-writer and tests.md by the test-writer — each from spec.md and
ux.md alone, so no design exists yet to shape the tests, and the
test-writer assigns `TC-001` onward itself; then tasks.md by the
spec-writer once tests.md exists, wiring every TC to exactly one
owner.

## Payloads

Every spawn is fresh and self-contained, in this order:

1. The header pair `- Model step: <economy|standard|step-up>` and
   `- Reasoning effort: <low|medium|high>` — from the brief, with the
   builder's last-attempt step-up as the one override.
2. The brief body (`agents/<role>.md`, frontmatter stripped) when the
   harness registers no type for the role.
3. `- Protocol: <absolute path to protocol/shared-protocol.md>`; a
   reviewer adds `- Rubric: <absolute path to protocol/rubrics/
   <lens>.md>`. Where sub-agents cannot read files, both are inlined
   byte-verbatim.
4. The inputs: the spec name and dir, the repo root, and the role's
   data — for a write-capable role, the `- Digest file:` path under
   `runs/digests/` its digest goes to; the task entry verbatim with
   the commands its proofs run, and the task's `notes/T###.md` under
   `### Fix-round evidence` when that file exists; the diff file and
   the path list, or the `SKIPPED` notice naming the `Touches:` files
   when `review diff` skipped; the open findings of the last round
   verbatim; the gate table.

`scripts/factory.py payload <spec> --role <role> [--task T###]
[--attempt N]` prints items 1, 3, and 4. `<skill_dir>` is resolved
once per session (`scripts/skill-dir.sh`).

## Digests

A role's reply opens with `tools: <the tools it actually holds>` and
carries one `digest:` line in the kit's grammar — every key present,
in order, no unknown key:

| Role | Grammar |
|---|---|
| researcher | `digest: sources <n> · questions <n> answered / <n> open · gaps <n>` |
| spec-writer | `digest: tier <tiny\|full> · FRs <n> · tasks <n> · TCs <n> · surfaces <list or none> · risk <low\|medium\|high> · ungrounded <text>` |
| test-writer | `digest: TCs <n> · requirement coverage <n>/<total> · untestable <text or none>` |
| builder | `digest: task T### · status <implemented\|already-satisfied\|blocked:<why>> · files <n> · commit-line <text> · deviation <none\|scope:<paths>\|spec-defect:<why>> · note <text or none>` |
| reviewer | `digest: lens <code\|security\|ux\|ui> · BLOCK <n> · WARN <n> · NIT <n>`, then one line per finding: `F-<lens>-<nn> · <BLOCK\|WARN\|NIT> · <path:line> · <rule> · <what>` — the counts match the lines listed |
| validator | `digest: verdict <APPROVE\|ESCALATE_HUMAN\|REWORK> · gates <n>/<n> green · blocks <n> · deviations <n> · reasons <text>` |

The line's last key takes the rest of the line, so its value may hold
no ` · ` at all — a separator there reads as a missing key and the
digest is malformed (exit 1).

A rule id is its rubric's number (`CODE-01`, `SEC-01`, `UX-01`,
`UI-01`). Zero findings is the expected answer for a clean diff.
`scripts/digest_schema.py validate <role> [variant] [file]
[--require-tools]` exits 0 valid · 1 malformed · 2 usage · 3 when the
`tools:` line lacks a tool the role requires. A malformed digest is a
fix-and-run-again refusal — never a fix round, never a status.

A write-capable role (spec-writer, test-writer, builder) writes its
digest, as its final action, to the `- Digest file:` path its payload
names under `runs/digests/` — the one write a role gets under `runs/`.
A read-only role returns its digest in conversation; the session
saves the reply verbatim to a file of its own, outside `runs/`, and
hands that path to the recording verb. A recording verb validates the
file, keeps a verbatim copy under `runs/digests/`, and only then
moves a marker.

A builder that disagrees with a finding does not work around it: it
implements what it can and reports
`deviation: spec-defect:<why>`. The validator adjudicates every
deviation before it approves.

## The engine (`scripts/factory.py`)

`<spec>` is a spec dir, `specs/<name>`, or a bare name under the
nearest `specs/`. Exit 2 is usage; exit 4 is an unknown spec, task,
reviewer, or gate, an off-vocabulary word, or a refused state.

| Verb | Writes | Exit |
|---|---|---|
| `next <spec>` | prints `NEXT: <station> — <state> — <why>` | 0 |
| `state <spec> [--json]` | one line per station; `--json`: `{"spec", "stations": {name: {"state", "reason"}}}` | 0 |
| `wave plan <spec> [--json]` | the admitted ids, then the deferred and blocked lines | 0 |
| `wave claim <spec> --task T###` | `(in-progress)` + a ledger row | 0 |
| `wave done <spec> --task T### --digest F [--round N]` | validates the builder digest, then `(implemented)` — and `(fixed N/3)` with `--round N` — or `(blocked)` as its status says, + a ledger row | 0 · 1 malformed · 3 tools short |
| `wave reopen <spec> --task T###` | removes `(in-progress)` and `(blocked)` | 0 |
| `review plan <spec> [--explain]` | one reviewer per line, the reason with `--explain` | 0 |
| `review diff <spec> [--base R]` | `runs/review/diff.patch` and `paths.txt` | 0 |
| `review record <spec> --attempt N --reviewer R --digest F` | `runs/review.json` + a ledger row | 0 · 1 malformed · 3 tools short |
| `review verdict <spec>` | `incomplete` · `clean` · `rework` · `stuck` · `exhausted` | 0 clean · 1 otherwise · 3 none recorded |
| `review rework <spec> --attempt N [--override]` | `(fix N/3)` on the owning tasks, the round marked `rework`, any validator verdict voided | 0 · 4 past the cap, no unstruck task to open the round on, or the round already open on a target (nothing written) |
| `review resolve <spec> --finding F-<…> --status rejected --why "<text>"` | the finding's status in `runs/review.json` | 0 |
| `gate run <spec> [--json]` | a `gate` row in the ledger | 0 green · 1 otherwise |
| `gate rule <spec> --gate <name> --ruling "<text>"` | the ruling, with the skip it covers, as a `gate` row in the ledger | 0 · 4 not a SKIPPED row of the current run |
| `validate record <spec> --digest F` | `runs/validate.json` + a ledger row | 0 · 1 malformed · 3 tools short |
| `lock <spec> [--relock]` | `contract.lock.json` | 0 · 4 unless `Status: approved`, or locked without `--relock` |
| `payload <spec> --role <role> [--task T###] [--attempt N]` | the engine-owned payload lines | 0 |
| `ledger verify <spec>` | `OK`, or the first broken link | 0 · 1 |

The engine is the sole writer of task markers, `runs/`, and
`contract.lock.json` — a write-capable role's own digest file excepted;
only the session writes `[x]`, `Status`, and `Delivered`, and
`notes/` is append-only for the builder and the session.
`scripts/check.py <spec> [--intent-only | --contract-only] [--json]`
is the contract validator (PASS/FAIL lines; `--json`: `{"ok",
"problems": [{"section", "message"}]}`): intent — exists, filled, 0
open markers, a Baseline; contract — the headers are on-vocabulary,
the tier's files exist and are filled, FR/NFR ids are unique, every TC
proves an existing requirement and has exactly one owner, every task
cites an existing requirement, every task carries a `Touches:` line;
`--contract-only` additionally fails when `Status: approved` and the
lock's fingerprint differs.

### The ledger

One JSON object per line in `runs/ledger.jsonl`:
`{"ts", "kind", "spec", "data", "prev", "sha"}` — kinds `wave`,
`review`, `gate`, `validate`, `lock`. `prev` is the previous row's
`sha` (`genesis` for the first); `sha` is the sha256 of the row's
canonical JSON without its `sha` key. A row that writes or removes
one of the records — `contract.lock.json`, `runs/review.json`,
`runs/validate.json` — carries `records`, each one's sha256 (null when
removed); `ledger verify` also fails when a record differs from its
last ledger entry, or exists with none. The ledger is verified before
every verb: while `ledger verify` fails, every verb but `ledger
verify` exits 1 and writes nothing — a broken chain stops the line.
An unreadable `runs/review.json` or `runs/validate.json` stops it the
same way. A reader skips a malformed row and never raises on one.

Writing verbs hold an OS lock on `runs/.write.lock` for their whole
run, so they never interleave; a verb waits up to `WRITE_LOCK_WAIT_S`
(120 s) and then exits 1. The lock ends with its process, so a crashed
writer leaves nothing to clear; the file itself is never removed. A
lock file another user owns is opened read-only and locked the same
way; a filesystem that cannot lock at all exits 1 at once. A git
command that fails during `review diff` or `review plan` exits 1; it
never yields an empty diff.

### Records the session keeps

- `notes/T###.md` — each fix round's evidence: the findings, what was
  tried, what failed — appended, never rewritten.
- The commit-gate summary, shown before the yes: the gate table, every
  finding with its resolution or ruling, every deviation, the files
  changed, and anything irreversible.
