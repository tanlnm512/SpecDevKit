# PR #15 review: `feat(spec-factory): add the five-station doc-state factory skill`

- PR: https://github.com/tanlnm512/SpecDevKit/pull/15
- Merge commit `abebf14` on `main` (base `9862739`, branch tip `39e63f8`), reviewed 2026-12-04
- Scope: 79 files, +10,537/-75. Adds `skills/spec-factory/` and its generated
  personas, manifests, CI step, docs and tooling pins
- Status: findings only, nothing was posted to the PR. Every finding below was
  reproduced on a scratch copy built from the shipped templates; the repository
  working tree was not modified
- Resolution: 2026-12-04 — all seventeen fixed on
  `docs/pr-15-spec-factory-review`; see
  [Resolution](#resolution--2026-12-04) for the fix and the evidence per
  finding, and [Appendix C](#appendix-c--verify-csh-f8-f9-f10-f16-f17-and-the-document-facts)
  for the repro script the findings above did not carry
- Not re-reported: the limits the PR description already owns (no test for the
  1800 s gate timeout, undetectable loss of the last gate rows, crash between a
  record write and its ledger row, Windows lock path, the "cannot lock"
  refusal, no live agent run, unverified spec-ship/spec-release hand-off)

## Summary

The mechanics hold up: drift check is clean, the skill suite passes 48 tests and
the tooling suite 309 (matching the PR's claims), the root personas are
byte-identical to their sources, and a full walk of the shipped templates
through check, lock, waves, review, gates and validation reaches `done` with an
intact ledger. The defects cluster in the fix-round loop (F1, F2), with
additional engine crashes on inputs the kit otherwise tolerates (F3, F4) and a
set of smaller doc-versus-code divergences.

| ID | Priority | Location | One-line |
|----|----------|----------|----------|
| F1 | P1 | `scripts/factory.py:1024` | A fix round opened by a validator REWORK can never be re-opened by a BLOCK |
| F2 | P1 | `agents/factory-builder.md:50` | Builder brief demands fix-round evidence that nothing puts in the payload |
| F3 | P2 | `scripts/factory.py:1103` | Non-UTF-8 bytes in git or gate-command output crash the engine |
| F4 | P2 | `scripts/docstate.py:39` | The "no template placeholder survives" gate cannot see most shipped placeholders |
| F5 | P3 | `scripts/factory.py:78` | Atomic writes reset every rewritten file to mode 0600 |
| F6 | P3 | `scripts/docstate.py:120` | Marker verbs rewrite replace-decoded text, turning non-UTF-8 bytes into U+FFFD |
| F7 | P3 | `scripts/docstate.py:597` | Bracket-only `Touches:` entries expand as character-class globs |
| F8 | P3 | `scripts/factory.py:1440` | Validator payload carries no SKIPPED notice when the diff is skipped |
| F9 | P3 | `protocol/review-protocol.md:106` | Claims a Grep/Glob handshake refusal the schema never enforces |
| F10 | P3 | `protocol/shared-protocol.md:70` | Digest rules omit the enforced last-key "no separator" constraint |
| F11 | P3 | `references/sizing.md:75` | Calls the `none` surface value off-vocabulary; the engine accepts it |
| F12 | P3 | `SKILL.md:102` | Says only the session writes `notes/T###.md`; the builder brief says otherwise |
| F13 | P3 | `scripts/docstate.py:369` | `MANUAL` proof reason keeps its separator and is doubled in the payload |
| F14 | P3 | `agents/factory-builder.md:59` | Reads tech.md unconditionally; tiny tier has no tech.md |
| F15 | P3 | `references/model-assignment.md:14` | Cites `tools/brief_grammar.py`, which does not ship with the skill |
| F16 | P3 | `scripts/contract.py:27` | Four vocabulary constants have no reader; the engine hardcodes the same strings |
| F17 | P3 | `tools/grade.py:266` | `spec-factory` in `known` with no mapping defeats the "named, not zeroed" rule |

All paths are relative to `skills/spec-factory/` unless stated otherwise.

## Evidence baseline

Commands run on the merged tree before any finding was accepted:

```
$ python3 tools/drift-check.py                       -> exit 0, all OK
$ skills/spec-factory/tests/run.sh                   -> exit 0, 48 tests
$ tools/tests/run.sh                                 -> exit 0, 309 tests
$ git status --short                                 -> clean
```

Scratch runs lived under the system temp directory and wrote nothing inside
the repository. The two repro scripts they relied on are included in
[Appendix A](#appendix-a--reworkpy-f1-f2) and
[Appendix B](#appendix-b--verifypy-f3-f4-f5-f6-f7-f13); each runs from the
repository root (`python3 <script>.py`) and rebuilds its evidence from scratch.

---

## F1 [P1] A fix round opened by a validator REWORK can never be re-opened by a BLOCK

**Where:** `scripts/factory.py:1024-1029` (`cmd_review_rework`), with
`_add_marker` at `scripts/factory.py:243-246` and `cmd_wave_done` at
`scripts/factory.py:832-834`.

**Claim.** Fix-round markers are keyed by the review-attempt number
(`(fix {args.attempt}/3)`), and `_add_marker` is a no-op when the token is
already on the line. After a validator REWORK, `review rework --attempt 2` uses
attempt 2's number before review attempt 2 has run. If that attempt returns a
BLOCK, the documented next step is `review rework --attempt 2` again: the verb
prints "opened fix round 2/3" and exits 0 while changing nothing. `next` keeps
reporting the build as done, so attempt 3 reviews the unfixed tree, repeats the
BLOCK signature, and the line parks at `AWAITING HUMAN (review stuck)`. One
attempt is burned and no builder is ever sent.

**Evidence.** Appendix A, steps 1-4, run from the repository root on the
merged tree (digest paths abbreviated):

```
-- 1. validator REWORK opens fix round 2
$ factory.py review rework specs/demo --attempt 2  -> exit 0
    opened fix round 2/3 on: T001, T002
      - [ ] T001 (implemented) (fix 2/3) x (FR-001)
$ factory.py wave done specs/demo --task T001 --digest .../builder-T001-a2.md --round 2  -> exit 0
    done T001: implemented
      - [ ] T001 (implemented) (fix 2/3) (fixed 2/3) x (FR-001)      <- wave done only appends (fixed N/3)

-- 2. review attempt 2 (the round the validator opened) returns a BLOCK on src/a.py
$ factory.py review record specs/demo --attempt 2 --reviewer code --digest .../code-a2.md  -> exit 0
    recorded code attempt 2: BLOCK 1 WARN 0 NIT 0
$ factory.py review verdict specs/demo  -> exit 1
    rework
    review: READY — 1 open BLOCK(s) in round 2 — run review rework --attempt 2

-- 3. the documented next step: review rework --attempt 2
$ factory.py review rework specs/demo --attempt 2  -> exit 0
    opened fix round 2/3 on: T001                                   <- reports success
      - [ ] T001 (implemented) (fix 2/3) (fixed 2/3) x (FR-001)      <- but the line is unchanged: no open fix round
$ factory.py next specs/demo  -> exit 0
    NEXT: review — READY — round 2 sent back and built — ready for review attempt 3
$ factory.py state specs/demo  -> exit 0
    build: done — all tasks implemented                             <- no builder is sent

-- 4. nothing changed, so attempt 3 repeats the signature
$ factory.py review record specs/demo --attempt 3 --reviewer code --digest .../code-a3.md  -> exit 0
    recorded code attempt 3: BLOCK 1 WARN 0 NIT 0
$ factory.py review verdict specs/demo  -> exit 1
    stuck
$ factory.py next specs/demo  -> exit 0
    NEXT: review — AWAITING HUMAN (review stuck) — BLOCK signature 827beb111dbd6182 repeated from attempt 2
```

The same sequence with a review-opened first round (BLOCK, rework, fix) does
not collide only because each later attempt carries a new number. No test in
`tests/test_factory.py` covers a validator REWORK followed by a BLOCK.

**Suggested fix.** Derive the fix-round number from the next unused round
rather than from the review-attempt number (or have `review rework` replace an
existing same-number marker with the next one), and make the verb exit non-zero
when it changed no task line instead of printing "opened fix round".

---

## F2 [P1] The builder brief demands fix-round evidence that nothing puts in the payload

**Where:** `agents/factory-builder.md:50-54`; the producing verb is the builder
branch of `cmd_payload` in `scripts/factory.py`.

**Claim.** The brief makes notes evidence mandatory on every fix round, but the
payload the engine emits never contains it and no playbook tells the session to
add it. A builder that follows its brief returns `blocked: no failure
evidence`; `wave done` then marks the task blocked and the BLOCK-to-fix loop
stalls at `AWAITING HUMAN`.

**Evidence.**

The brief, `agents/factory-builder.md:50-54`:

```
3. On a fix round: the round's findings verbatim and the accumulated
   evidence from `notes/T###.md`. That embedded evidence is the whole
   story — never rely on memory of an earlier attempt. A fix-round
   payload without recorded evidence → return `blocked: no failure
   evidence`, implement nothing.
```

No code reads `notes/`:

```
$ rg -n "notes" skills/spec-factory/scripts/factory.py
7:session writes [x], Status, Delivered, and notes/.            <- module docstring; the only hit
```

The payload on a task with an open fix round, with `notes/T001.md` present on
disk (Appendix A, step 5, writes the file with a `## Fix-round evidence`
section before running the verb):

```
$ factory.py payload specs/demo --role factory-builder --task T001 --attempt 3  -> exit 0
### Task
- [ ] T001 (implemented) (fix 2/3) (fixed 2/3) x (FR-001)
### Proofs
- TC-001: `true`
### Open findings from last attempt
F-code-01 · BLOCK · src/a.py:1 · CODE-01 · still wrong
    payload lines mentioning notes/evidence: []
```

The playbooks assign the notes to a later step and never to the payload:
`stations/build.md:48` and `:99` ("Session appends fix-round evidence to
`specs/<name>/notes/T###.md`", after the builder finishes);
`stations/build.md` step 4 asks the session to confirm only the task entry, the
proof commands and the open BLOCK findings; `contracts/run.md` § Payloads lists
the same three items for the builder.

**Suggested fix.** In the builder branch of `payload`, append `notes/T###.md`
when it exists for the task (a first fix round has none yet, so the brief's
`blocked` rule also needs a "when a notes file exists" condition), or remove
the rule from the brief.

---

## F3 [P2] Non-UTF-8 bytes in git or gate-command output crash the engine

**Where:** `scripts/factory.py:1103-1106` (`_run_gate_command`),
`scripts/factory.py:442-444` and `:454-456` (`_git_changed_and_diff`, called
from `:494` for the `state`/`next` staleness check and from `:883` for
`review diff`).

**Claim.** These `subprocess.run(..., text=True)` calls decode strictly, while
every file read in the kit uses `errors="replace"` (`docstate._read_text`,
`read_ledger`). A single non-UTF-8 byte in a diff or in a check command's
output raises `UnicodeDecodeError`: the verb exits 1 with a traceback, and
`gate run` dies before `_append_ledger`, so the FAIL row the contract requires
is never written.

**Evidence.** Appendix B, section (d): a git repo with one commit, spec locked,
then one Latin-1 byte appended to a tracked file:

```
  _git_changed_and_diff CRASH: UnicodeDecodeError 'utf-8' codec can't decode byte 0xe9 in position 116: invalid continuation byte
```

`**Checks**` set to the backticked command `printf "caf\351"` (emits bytes
`63 61 66 e9`):

```
$ factory.py gate run specs/demo  -> exit 1
    ...
      File ".../subprocess.py", line 403, in _translate_newlines
        data = data.decode(encoding, errors)
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 3: unexpected end of data
  ledger rows before gate run: 1, after: 1          <- no FAIL row recorded
```

**Suggested fix.** Pass `errors="replace"` on these runs and map a decode
failure to a FAIL row (gate) or a `FactoryError` (git).

---

## F4 [P2] The "no template placeholder survives" gate cannot see most shipped placeholders

**Where:** `scripts/docstate.py:39-40` (`PLACEHOLDER`), used by
`docstate.read_intent` (`:145`) and `check.py:_filled` (`:75`).

**Claim.** The regex matches only `<` + a lowercase word + `>` (letters,
spaces, hyphens). The shipped templates' sentence placeholders start with a
capital or contain digits, so they are never reported. With only the
regex-visible tokens filled, the discover and spec criteria "is filled (no
template placeholder survives)" pass on a mostly unfilled document.

**Evidence.** Appendix B, section (a)-(c): every placeholder the regex sees is
replaced, every other `<...>` token is left exactly as shipped.

```
  intent.md: 4 template tokens still in the file, unseen by the gate, e.g. ["<Explicit non-goal or question deferred with the user's assent and why.>", '<Named assumption accepted by the user and what would invalidate it.>']
  spec.md:   5 ... e.g. ['<Explicit non-goals deferred out of this change.>', '<Failure mode or dependency risk>']
  tech.md:  12 ... e.g. ['<Area>', '<Breaking changes and caller migration path.>']
  ux.md:    15 ... e.g. ['<ARIA roles/labels, status announcements, contrast bounds.>', '<Actionable error copy stating what failed and how to recover.>']

$ check.py specs/demo --intent-only  -> exit 0
    PASS demo: intent.md exists, is filled, holds no open NEEDS CLARIFICATION marker, and carries a Baseline
$ check.py specs/demo                -> exit 0
    PASS demo: intent.md exists, is filled, ...; headers on-vocabulary; the tier's files exist and are filled; ...
```

So a spec whose "Problem", "Non-goals", "Assumptions", "Failure mode" and
"Breaking changes" sections are still the template's own sentences passes both
the intent gate and the contract gate, and the discover and spec stations turn
`done`.

Direct regex checks:

```
'<YYYY-MM-DD>'                  -> NOT detected
'<FR-001 short description>'    -> NOT detected
'<name>'                        -> placeholder
'<one-line summary>'            -> placeholder
```

**Suggested fix.** Match any `<...>` token that is not an HTML element and not
preceded by a word character (keeping the `Promise<string>` exclusion), e.g.
`(?<!\w)<(?!(?:html|...)[ >])[A-Za-z][^<>\n]*>`.

---

## F5 [P3] Atomic writes reset every rewritten file to mode 0600

**Where:** `scripts/factory.py:78-82` (`_atomic_write`); the shared-tree
support it undermines is `scripts/factory.py:124-127` (read-only fallback for
another user's lock file).

**Evidence.** Modes after a walk of the templates, from Appendix B's last
section and from an earlier full walk (`stat`):

```
  0o600 tasks.md
  0o600 runs/ledger.jsonl
  0o600 contract.lock.json
  0o644 spec.md                      <- never rewritten by the engine

$ stat -f '%Sp %N' specs/demo/tasks.md specs/demo/runs/ledger.jsonl specs/demo/contract.lock.json specs/demo/spec.md
-rw------- .../specs/demo/tasks.md
-rw------- .../specs/demo/runs/ledger.jsonl
-rw------- .../specs/demo/contract.lock.json
-rw-r--r-- .../specs/demo/spec.md
```

`tempfile.mkstemp` creates 0600 files and `os.replace` keeps that mode. On a
tree shared between two OS users, the second user's verbs then fail with
`PermissionError` tracebacks rather than the designed read-only fallback,
because `docstate.read_ledger` and `check.py:_filled` do not guard `read_text`
against `OSError`.

**Suggested fix.** Copy the target's existing mode (or 0644 masked by umask)
onto the temp file before `os.replace`.

---

## F6 [P3] Marker verbs rewrite replace-decoded text, turning non-UTF-8 bytes into U+FFFD

**Where:** `scripts/docstate.py:118-122` (`_read_text`, `errors="replace"`),
consumed by the whole-holder rewrites in `scripts/factory.py:255`
(`_rewrite_holder_lines`, called at `:782`, `:835`, `:862`, `:1029`).

**Evidence.** Appendix B, section (g): tasks.md holds one non-UTF-8 byte when
it is checked, approved and locked; the first marker verb then rewrites it.

```
$ check.py specs/demo --contract-only  -> exit 0
    PASS demo: headers on-vocabulary; the tier's files exist and are filled; ... (lock verified)
$ factory.py wave claim specs/demo --task T001  -> exit 0
    claimed T001
  tail before: b'note: caf\xe9\n'  after: b'note: caf\xef\xbf\xbd\n'  U+FFFD written: True
```

Nothing signals it: `check.py` reads through the same decoding and passed the
file, and `contract_fingerprint` (`docstate.py:439`) hashes the decoded text,
which the rewrite does not change, so the lock gate stays green while the
original bytes are gone.

**Suggested fix.** Decode holders strictly for the rewrite path and refuse with
a `FactoryError` naming the file and offset when a holder did not decode
cleanly.

---

## F7 [P3] Bracket-only `Touches:` entries expand as character-class globs

**Where:** `scripts/docstate.py:596-597` (`_has_glob` counts `[`) and
`:624-629` (`expand_touches`), against `:646-647` (`_is_pattern`, brackets
literal). Consumers: `compute_wave_plan` at `scripts/factory.py:322-326` and
`cmd_review_rework` at `:1006-1015`.

**Claim.** run.md documents a bracket-only entry such as `app/[id]/page.tsx`
as a literal path. `touches_overlap` honours that, but `expand_touches` treats
the entry as a glob whenever the file does not exist yet (the normal case
before a build): the path is dropped from the task's set, or a character-class
sibling is added.

**Evidence.** Appendix B, section (e), with `app2/i/page.tsx` present as a
file and nothing under `app4/`:

```
  app2/[id]/page.tsx (file absent, sibling i/ exists): ['app2/i/page.tsx']     <- a different file joins the task's set
  app4/[id]/page.tsx (nothing on disk)             : []                        <- the literal path is dropped
  app4/plain/page.tsx (nothing on disk)            : ['app4/plain/page.tsx']   <- a plain path is kept
  touches_overlap(app2/[id]/page.tsx, app2/i/page.tsx): False                   <- the pairwise check disagrees
```

Consequence: `wave plan` defers the task that owns `app2/i/page.tsx` as
"overlaps" a task that does not touch it, and `review rework` can open a fix
round on the wrong task because it tests `bpath in pset`.

**Suggested fix.** Make `_has_glob` ignore brackets, as `_is_pattern` does.

---

## F8 [P3] Validator payload carries no SKIPPED notice when the diff is skipped

**Where:** `scripts/factory.py:1437-1443` (validator branch of `cmd_payload`);
the promise is `agents/factory-validator.md:52-53`; the skip itself is
documented at `contracts/run.md:240`.

**Evidence.** The brief:

```
2. The diff file — `runs/review/diff.patch` — and the changed-path
   list (or the `SKIPPED` notice naming the `Touches:` files).
```

The code prints the two lines only `if ... .is_file()` and has no else branch
(the reviewer branch above it emits "- Diff: SKIPPED, read the files named in
tasks' Touches: lines"). In a non-git scratch dir where `review diff` printed
`SKIPPED (base unresolvable)`:

```
$ factory.py payload specs/demo --role factory-validator | grep -i "diff\|paths\|SKIPPED\|Touches"
    -> no match (grep exit 1)
```

**Suggested fix.** Mirror the reviewer branch's SKIPPED line in the validator
branch.

---

## F9 [P3] Protocol claims a Grep/Glob handshake refusal the schema never enforces

**Where:** `protocol/review-protocol.md:104-108`; the requirement it
overstates is `scripts/digest_schema.py:122` (`"reviewer": (("Read",),)`).

**Evidence.**

```
review-protocol.md:106: missing `Read`, `Grep`, or `Glob` is refused whole by
review-protocol.md:107: `scripts/digest_schema.py` (exit 3) as a failed spawn, never a fix round.

$ printf 'tools: Read\ndigest: lens code · BLOCK 0 · WARN 0 · NIT 0\n' | python3 scripts/digest_schema.py validate reviewer code --require-tools
valid: reviewer code
exit=0
```

**Suggested fix.** Add `Grep` and `Glob` to the reviewer requirement, or
correct the sentence to `Read`.

---

## F10 [P3] Digest rules omit the enforced last-key "no separator" constraint

**Where:** `protocol/shared-protocol.md:66-72`; the enforced rule is
`scripts/digest_schema.py:261`.

**Evidence.**

```
$ printf 'tools: Read, Grep, Glob, Bash, Write, Edit\ndigest: task T001 · status implemented · files 1 · commit-line none · deviation none · note cmd red · fixed in src/a.py\n' \
    | python3 scripts/digest_schema.py validate builder
malformed: `note` is the line's last key and holds no ` · ` — got `cmd red · fixed in src/a.py`
exit=1
```

Four briefs put free text in the last key (`note`, `reasons`, `ungrounded`,
`untestable`); `review-protocol.md` warns about the separator for the
reviewer's `<what>`, the shared rules and the four briefs do not.

**Suggested fix.** State the rule in the Digest validation section and next to
the free-text keys.

---

## F11 [P3] Calls the `none` surface value off-vocabulary; the engine accepts it

**Where:** `references/sizing.md:74-76`, against `scripts/docstate.py:206`
and `contracts/run.md:55`.

**Evidence.**

```
sizing.md:74: Omit the `**Surfaces**:` line entirely if none apply — never write
sizing.md:75: off-vocabulary words like `backend` or `none` (an off-vocabulary token
sizing.md:76: fails `scripts/check.py`).

docstate.py:206:         if surfaces == ["none"]:          -> surfaces = []  (no surface)
run.md:55:        spaces; `none` names no surface
```

**Suggested fix.** Drop `none` from the sizing.md sentence.

---

## F12 [P3] Says only the session writes `notes/T###.md`; the builder brief says otherwise

**Where:** `SKILL.md:100-102`, against `agents/factory-builder.md:129-130`,
`protocol/shared-protocol.md:20`, `contracts/run.md:417`.

**Evidence.**

```
SKILL.md:100: - **Strict write split** — only `scripts/factory.py` writes task markers,
SKILL.md:101:   `runs/`, and `contract.lock.json`; only the session writes `[x]`,
SKILL.md:102:   `**Status**`, `**Delivered**`, and `notes/T###.md`.

factory-builder.md:129:   `runs/digests/` and `notes/T###.md` for your own task id (append,
shared-protocol.md:20:  (plus append-only `specs/<name>/notes/T###.md` for its own task id).
run.md:417: `notes/` is append-only for the builder and the session.
```

**Suggested fix.** Align SKILL.md with run.md ("the builder appends its own
task's notes; the session appends fix-round evidence").

---

## F13 [P3] `MANUAL` proof reason keeps its separator and is doubled in the payload

**Where:** `scripts/docstate.py:369-370` (`_parse_test_cases`), rendered at
`scripts/factory.py:1396-1397`; the canonical form is `contracts/run.md:86`.

**Evidence.**

```
$ python3 -c '... docstate._parse_test_cases(["### TC-001 — locks out", "- **Proves**: FR-001", "- **Proof**: MANUAL — no browser automation", ...])'
manual_why = '— no browser automation' => payload line: - TC-001: MANUAL — — no browser automation
manual_why = '- no browser automation' => payload line: - TC-002: MANUAL — - no browser automation
```

`value[6:].lstrip("—-")` runs before `.strip()`, so the leading space blocks
the strip. `checks_command` (`docstate.py:230`) orders the same cleanup
correctly.

**Suggested fix.** `value[6:].strip().lstrip("\u2014-").strip()`.

---

## F14 [P3] Reads tech.md unconditionally; tiny tier has no tech.md

**Where:** `agents/factory-builder.md:59-60`, against `contracts/run.md:41`.

**Evidence.**

```
factory-builder.md:59: 1. Read the task entry, the FR/NFR it cites, and tech.md's design and
factory-builder.md:60:    `§ Code state` for the area. ...

run.md:41: At `Tier: tiny` there is no tech.md, tasks.md, or tests.md: spec.md
```

The builder payload carries no tier field to condition on; the reviewer briefs
do condition ("tech.md and ux.md at full tier").

---

## F15 [P3] Cites `tools/brief_grammar.py`, which does not ship with the skill

**Where:** `references/model-assignment.md:13-14`, against `AGENTS.md:68`.

**Evidence.**

```
model-assignment.md:13: Every brief under `agents/` uses three independent keys validated by
model-assignment.md:14: `tools/brief_grammar.py`:

AGENTS.md:68:   ships alone (marketplace `source: ./skills/<name>`), so content used
```

The skill is packaged from `./skills/spec-factory` alone, so an installed copy
has no `tools/` directory. The seven sibling skills' `references/` files name
no `tools/*.py` path. The mention is descriptive, which bounds the harm to a
dangling pointer in run-time-visible text.

---

## F16 [P3] Four vocabulary constants have no reader; the engine hardcodes the same strings

**Where:** `scripts/contract.py:27` (`HUMAN_GATES`), `:99` (`REVIEW_VERDICTS`),
`:100` (`VALIDATE_VERDICTS`), `:104` (`DIGEST_ROLES`). The module docstring
(`:1-15`) calls itself "the spec-factory run contract's single declarative
source ... the leaf everything else reads".

**Evidence.** Repository-wide search, tests included:

```
HUMAN_GATES: ./skills/spec-factory/scripts/contract.py
REVIEW_VERDICTS: ./skills/spec-factory/scripts/contract.py
VALIDATE_VERDICTS: ./skills/spec-factory/scripts/contract.py
DIGEST_ROLES: ./skills/spec-factory/scripts/contract.py
```

The same vocabularies live as literals in the engine:

```
factory.py:556:  out["discover"] = {"state": "AWAITING HUMAN (grill)",
factory.py:583:      out["spec"] = {"state": "AWAITING HUMAN (confirm spec)",
factory.py:683:              "state": "AWAITING HUMAN (commit)",
factory.py:383-413:  return "rework" / "incomplete" / "clean" / "stuck" / "exhausted"
factory.py:680:  elif val["verdict"] == "APPROVE":
```

Nothing keeps the pairs in step. Smaller version: build the literals from the
constants, or drop the four constants.

---

## F17 [P3] `spec-factory` in `known` with no mapping defeats the "named, not zeroed" rule

**Where:** `tools/grade.py:262-268`.

**Evidence.**

```
$ python3 -B -c "import sys; sys.path.insert(0,'tools'); import grade; print(grade.skill_dogfood('spec-factory'))"
{'earned': 0, 'max': 7, 'detail': 'no own-type artifacts found in this repo'}
```

The comment above the `known` tuple reads "Distinguish 'nothing of its type
exists' from a mapping blind spot: an unmapped skill must be named, not
silently zeroed." `skill_dogfood_targets("spec-factory")` returns `[]` (no
branch for it), so the PR's addition of `"spec-factory"` to `known` produces
the "nothing of its type exists" message for a skill that is simply unmapped.

---

## Considered and not reported

| Candidate | Why not |
|-----------|---------|
| Contract fingerprint ignores line endings and invalid bytes | Benign normalisation: the decoded text, and so the contract, is unchanged |
| Digest counts include finding lines above the digest | The protocol requires the digest right after `tools:`; refusing a misplaced finding is consistent |
| A task holding only `(fixed N/3)` vanishes from `wave plan` | The engine never writes that marker shape; needs a hand edit |
| `Touches:` entries outside the repo root | Needs a malformed spec entry |
| Tracebacks on a missing `git` binary or an unreadable file | Fail closed (exit 1); the unreadable-file case is folded into F5 |
| Unpinned copies: run.md's station table, the timeout numbers, `ROLES` vs brief frontmatter, TIER/RISK enums | No documented rule to cite |
| Dead code: `docstate.read_review`, `digest_schema.FINDINGISH` | Real, but no reader and no consequence; left as cleanup |
| `observations/` files not linked from SKILL.md | Siblings link theirs; no recorded rule requires it |
| GLOSSARY persona row admitting the `factory-` prefix | Taste |
| `skill-dir.sh` scanning the project plugin root after the `$HOME` roots | Same order as the sibling skills; comment says "project before home" |

---

## Appendix A — `rework.py` (F1, F2)

Save as `rework.py` and run from the repository root: `python3 rework.py`
(`SPECDEVKIT_REPO=/path/to/checkout` overrides the location). It builds a spec
from the shipped templates in a scratch git repo under the system temp
directory and walks the verbs. Digest bodies are synthetic, as in the skill's
own end-to-end test.

```python
"""F1 / F2 repro: validator REWORK, then a BLOCK in the round it opened.

Run from the repository root:  python3 rework.py
Builds a spec from the shipped templates in a scratch git repo and walks
the engine verbs with synthetic digests (as the skill's own end-to-end
test does). Writes nothing inside the repository.
"""
import os, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(os.environ.get('SPECDEVKIT_REPO', Path.cwd()))
S = REPO / 'skills/spec-factory/scripts'
T = REPO / 'skills/spec-factory/templates'
sys.path.insert(0, str(S))
import docstate  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix='sf-rw-'))
subprocess.run(['git', 'init', '-q', str(tmp)], check=True)
spec = tmp / 'specs/demo'
spec.mkdir(parents=True)
common = {'<name>': 'demo', '<version @ sha>': '1.0 @ abcdef1234', '<YYYY-MM-DD>': '2026-12-04'}
repl = {'spec.md': {'<repo check command>': 'true'}, 'tests.md': {'<command>': 'true'},
        'tasks.md': {'<path-a>': 'src/a.py', '<path-b>': 'src/b.py'}}
for name in ('intent.md', 'spec.md', 'tech.md', 'tests.md', 'tasks.md', 'ux.md'):
    t = (T / name).read_text(encoding='utf-8')
    for k, v in {**common, **repl.get(name, {})}.items():
        t = t.replace(k, v)
    (spec / name).write_text(docstate.PLACEHOLDER.sub('x', t), encoding='utf-8')
(spec / 'spec.md').write_text((spec / 'spec.md').read_text().replace('**Status**: draft', '**Status**: approved'))


def run(*a):
    p = subprocess.run([sys.executable, str(S / 'factory.py'), *a], capture_output=True, text=True, cwd=tmp)
    print(f"$ factory.py {' '.join(a)}  -> exit {p.returncode}")
    for line in (p.stdout + p.stderr).strip().splitlines():
        print('    ' + line[:200])
    return p


def tasks():
    return [l for l in (spec / 'tasks.md').read_text().splitlines() if l.startswith('- [')]


def build(tid, round_=None):
    run('wave', 'claim', 'specs/demo', '--task', tid)
    (spec / 'runs/digests').mkdir(parents=True, exist_ok=True)
    d = spec / f'runs/digests/builder-{tid}-a{round_ or 0}.md'
    d.write_text('tools: Read, Grep, Glob, Bash, Write, Edit\n'
                 f'digest: task {tid} · status implemented · files 1 · commit-line none · deviation none · note none\n')
    a = ['wave', 'done', 'specs/demo', '--task', tid, '--digest', str(d)]
    if round_:
        a += ['--round', str(round_)]
    run(*a)


def record(attempt, blocks=()):
    for lens in ('code', 'security', 'ux'):
        lines = [f'F-code-01 · BLOCK · src/a.py:1 · CODE-01 · still wrong'] if lens in blocks else []
        f = tmp / f'{lens}-a{attempt}.md'
        body = f'tools: Read, Grep, Glob\ndigest: lens {lens} · BLOCK {len(lines)} · WARN 0 · NIT 0\n'
        f.write_text(body + ''.join(l + '\n' for l in lines))
        run('review', 'record', 'specs/demo', '--attempt', str(attempt), '--reviewer', lens, '--digest', str(f))


run('lock', 'specs/demo')
build('T001'); build('T002')
record(1)
run('gate', 'run', 'specs/demo')
v = tmp / 'val-REWORK.md'
v.write_text('tools: Read, Grep, Glob\ndigest: verdict REWORK · gates 4/4 green · blocks 0 · deviations 0 · reasons needs polish\n')
run('validate', 'record', 'specs/demo', '--digest', str(v))
run('next', 'specs/demo')
print('-- 1. validator REWORK opens fix round 2')
run('review', 'rework', 'specs/demo', '--attempt', '2')
print('    tasks:', *tasks(), sep='\n      ')
build('T001', 2); build('T002', 2)
print('    tasks after build:', *tasks(), sep='\n      ')
run('state', 'specs/demo')
print('-- 2. review attempt 2 (the round the validator opened) returns a BLOCK on src/a.py')
record(2, blocks=('code',))
run('review', 'verdict', 'specs/demo')
run('state', 'specs/demo')
print('-- 3. the documented next step: review rework --attempt 2')
run('review', 'rework', 'specs/demo', '--attempt', '2')
print('    tasks:', *tasks(), sep='\n      ')
run('next', 'specs/demo')
run('state', 'specs/demo')
print('-- 4. nothing changed, so attempt 3 repeats the signature')
record(3, blocks=('code',))
run('review', 'verdict', 'specs/demo')
run('next', 'specs/demo')
print('-- 5. F2: the builder payload on the open fix round, with notes/T001.md on disk')
(spec / 'notes').mkdir(exist_ok=True)
(spec / 'notes/T001.md').write_text('# T001\n\n## Fix-round evidence\n\nran `make test`, red once on rate limit\n')
p = run('payload', 'specs/demo', '--role', 'factory-builder', '--task', 'T001', '--attempt', '3')
print('    payload lines mentioning notes/evidence:',
      [l for l in p.stdout.splitlines() if 'notes' in l.lower() or 'evidence' in l.lower()])
```

## Appendix B — `verify.py` (F3, F4, F5, F6, F7, F13)

Save as `verify.py` and run from the repository root: `python3 verify.py`.
Every placeholder the gate's regex sees is replaced with `filled`; every
other `<...>` token is left exactly as the template ships it.

```python
"""F3-F7, F13 repros on a scaffold built from the shipped templates.

Run from the repository root:  python3 verify.py
Every placeholder the gate's regex sees is replaced with 'filled'; every
other `<...>` token is left exactly as the template ships it. Writes
nothing inside the repository.
"""
import importlib.util, os, re, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(os.environ.get('SPECDEVKIT_REPO', Path.cwd()))
S = REPO / 'skills/spec-factory/scripts'
T = REPO / 'skills/spec-factory/templates'
sys.path.insert(0, str(S))
import docstate  # noqa: E402
GENERIC = docstate.PLACEHOLDER
F, C = str(S / 'factory.py'), str(S / 'check.py')
ENV = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}


def run(*a, cwd=None):
    p = subprocess.run([sys.executable, *a], capture_output=True, text=True, errors='replace', cwd=cwd, env=ENV)
    out = (p.stdout + p.stderr).strip().splitlines()
    print(f"$ {' '.join([Path(a[0]).name, *a[1:]])}  -> exit {p.returncode}")
    for line in out[-4:]:
        print('    ' + line[:200])
    return p


def tokens(text):
    return sorted(set(re.findall(r'<[^<>\n]{1,80}>', text)))


def unseen(text):
    seen = {m.group(0) for m in GENERIC.finditer(text)}
    return [k for k in tokens(text) if k not in seen and not k.startswith('<!--')]


tmp = Path(tempfile.mkdtemp(prefix='sf-p2-'))
subprocess.run(['git', 'init', '-q', str(tmp)], check=True)
subprocess.run(['git', '-C', str(tmp), 'config', 'user.email', 'r@e'], check=True)
subprocess.run(['git', '-C', str(tmp), 'config', 'user.name', 'r'], check=True)
spec = tmp / 'specs/demo'
spec.mkdir(parents=True)
(tmp / 'src').mkdir()
(tmp / 'src/a.py').write_text('a\n')

print('=== (a)(b)(c) F4: the gate vs the placeholders its regex cannot see')
left = {}
for name in ['intent.md', 'spec.md', 'tech.md', 'tests.md', 'tasks.md', 'ux.md']:
    t = (T / name).read_text(encoding='utf-8')
    t = t.replace('<version @ sha>', '1.0 @ abcdef1234')
    t = t.replace('<repo check command>', 'true').replace('<command>', 'true')
    t = t.replace('<path-a>', 'src/a.py').replace('<path-b>', 'src/b.py')
    left[name] = unseen(t)
    t = GENERIC.sub('filled', t).replace('**Status**: draft', '**Status**: approved')
    (spec / name).write_text(t)
    if name == 'tasks.md':
        # F6: one non-UTF-8 byte is present in tasks.md when it is checked, approved and locked
        with open(spec / name, 'ab') as fh:
            fh.write(b'note: caf\xe9\n')
for n, ks in left.items():
    print(f'  {n}: {len(ks)} template tokens still in the file, unseen by the gate, e.g. {ks[:2]}')
(spec / 'spec.md').rename(spec / 'spec.hold')
run(C, 'specs/demo', '--intent-only', cwd=tmp)
(spec / 'spec.hold').rename(spec / 'spec.md')
run(C, 'specs/demo', cwd=tmp)

print('\n=== (d) F3: non-UTF-8 bytes in the git diff and in a Checks command')
subprocess.run(['git', '-C', str(tmp), 'add', '-A'], check=True)
subprocess.run(['git', '-C', str(tmp), 'commit', '-qm', 'base'], check=True)
run(F, 'lock', 'specs/demo', cwd=tmp)
(tmp / 'src/b.py').write_text('b\n')
with open(tmp / 'src/a.py', 'ab') as fh:
    fh.write(b'# caf\xe9\n')
sp = importlib.util.spec_from_file_location('factory', F)
m = importlib.util.module_from_spec(sp); sys.modules['factory'] = m; sp.loader.exec_module(m)
try:
    print('  _git_changed_and_diff ->', m._git_changed_and_diff(spec, None)[:2])
except Exception as e:
    print('  _git_changed_and_diff CRASH:', type(e).__name__, str(e)[:110])
p = tmp / 'specs/demo/spec.md'
orig_checks = re.search(r'\*\*Checks\*\*:.*', p.read_text()).group(0)
bad_checks = '**Checks**: `printf "caf\\351"`'
p.write_text(p.read_text().replace(orig_checks, bad_checks))
print('  Checks line now:', re.search(r'\*\*Checks\*\*:.*', p.read_text()).group(0))
before = (spec / 'runs/ledger.jsonl').read_text().splitlines()
run(F, 'gate', 'run', 'specs/demo', cwd=tmp)
after = (spec / 'runs/ledger.jsonl').read_text().splitlines()
print(f'  ledger rows before gate run: {len(before)}, after: {len(after)}')
p.write_text(p.read_text().replace(bad_checks, orig_checks))   # byte-identical again

print('\n=== (e) F7: bracket-only Touches with a character-class sibling file on disk')
(tmp / 'app2/i').mkdir(parents=True)
(tmp / 'app2/i/page.tsx').write_text('x')
print('  app2/[id]/page.tsx (file absent, sibling i/ exists):', sorted(docstate.expand_touches(tmp, ['app2/[id]/page.tsx'])))
print('  app4/[id]/page.tsx (nothing on disk)             :', sorted(docstate.expand_touches(tmp, ['app4/[id]/page.tsx'])))
print('  app4/plain/page.tsx (nothing on disk)            :', sorted(docstate.expand_touches(tmp, ['app4/plain/page.tsx'])))
print('  touches_overlap(app2/[id]/page.tsx, app2/i/page.tsx):', docstate.touches_overlap(['app2/[id]/page.tsx'], ['app2/i/page.tsx']))

print('\n=== (f) F13: MANUAL proof reason parsing')
lines = ['### TC-001 — locks out after five failed attempts', '- **Proves**: FR-001', '- **Proof**: MANUAL — no browser automation',
         '### TC-002 — hyphen form', '- **Proves**: FR-002', '- **Proof**: MANUAL - no browser automation']
for c in docstate._parse_test_cases(lines):
    if c.get('manual'):
        print('  manual_why =', repr(c['manual_why']), '=> payload line: - %s: MANUAL — %s' % (c['id'], c['manual_why']))

print('\n=== (g) F6: the non-UTF-8 byte already in tasks.md through wave claim, then F5: file modes')
raw0 = (spec / 'tasks.md').read_bytes()
run(F, 'next', 'specs/demo', cwd=tmp)
run(C, 'specs/demo', '--contract-only', cwd=tmp)
run(F, 'wave', 'claim', 'specs/demo', '--task', 'T001', cwd=tmp)
raw1 = (spec / 'tasks.md').read_bytes()
print('  tail before:', raw0[-11:], ' after:', raw1[-13:], ' U+FFFD written:', b'\xef\xbf\xbd' in raw1)
for f in ['tasks.md', 'runs/ledger.jsonl', 'contract.lock.json', 'spec.md']:
    print(f'  {oct((spec / f).stat().st_mode & 0o777)} {f}')
```

---

## Resolution — 2026-12-04

All seventeen findings are fixed on branch `docs/pr-15-spec-factory-review`.
Each was verified two ways: its repro re-run on the fixed tree (the
Appendix A and B scripts unchanged, plus Appendix C for the findings they
do not cover), and a regression test written before its fix and seen red.
An independent read-only review pass then judged every finding against
per-finding acceptance criteria and raised five risks; two became fixes
(noted under F4 and F17) and three stand as designed (listed below).

| ID | Fix | Evidence on the fixed tree |
|----|-----|-----------------------------|
| F1 | `review rework` never reuses a round number a target carries — the next number no target carries is written — and refuses with exit 4, nothing written, when there is no unstruck target or the round is already open on a target. Stdout and the ledger row carry the number actually opened. | Appendix A step 3: `opened fix round 3/3 on: T001`, then `NEXT: build — READY — 1 task(s) ready: T001` (was a hollow `2/3`, then `NEXT: review … attempt 3`). Tests: `test_validator_rework_then_block_opens_a_new_fix_round`, `test_review_rework_refuses_when_it_would_open_nothing`, `test_review_rework_refuses_while_a_target_still_builds_the_round` |
| F2 | The builder payload embeds `notes/T###.md` under `### Fix-round evidence` when the file exists; the brief's `blocked: no failure evidence` rule applies only when that file exists; run.md § Payloads and stations/build.md say so. | Appendix A step 5: the payload lines mentioning notes/evidence go from `[]` to the section and its content. Test: `test_builder_payload_embeds_fix_round_evidence` |
| F3 | Every `subprocess.run(..., text=True)` in `factory.py` passes `errors="replace"` (four sites). | Appendix B (d): no `UnicodeDecodeError`, and the gate row reaches the ledger (1 → 2; was 1 → 1 with a traceback). The run still exits 1 there because the script edits the locked `**Checks**` line — the `lock` gate reporting drift, which is correct. Tests: `test_gate_run_survives_non_utf8_command_output`, `test_review_diff_survives_non_utf8_bytes` |
| F4 | `PLACEHOLDER` matches any angle-bracketed run of prose that starts with a letter — capitals, digits, and a token that wraps onto the next line — while still excluding generics (`Promise<string>`), HTML elements and CommonMark autolinks. The gate saw 51 of the 97 placeholders the templates ship and now sees all 97; the "placeholder survived" messages name the token. | Appendix B (a)-(c): 0 unseen tokens in every template (was 4, 5, 12, 0, 0, 15). Appendix C's last section: a scaffold filled only where the old gate could see now fails both gates, naming `<YYYY-MM-DD>`. Tests: `test_placeholder_gate_sees_every_shipped_template_token` (an over-broad oracle over the seven templates), `test_placeholder_gate_sees_the_shapes_the_old_gate_missed`, `test_mostly_unfilled_intent_fails_naming_first_survivor`, the extended `test_generics_and_html_are_not_placeholders` |
| F5 | `_atomic_write` carries the target's existing mode onto the temp file; a new file gets `0o666 & ~umask`. | Appendix B (g): `0o644` on tasks.md, runs/ledger.jsonl and contract.lock.json (was `0o600`). Test: `test_atomic_writes_keep_the_file_mode` |
| F6 | `_rewrite_holder_lines` decodes the holder strictly and refuses, before any write, naming the file and the byte offset (exit 1). | Appendix B (g): `refused: tasks.md holds a byte that is not UTF-8 at offset 972`, the byte intact, `U+FFFD written: False`. Test: `test_marker_verb_refuses_to_rewrite_a_holder_that_is_not_utf8` |
| F7 | `_has_glob` is gone; `expand_touches` uses `_is_pattern`, so brackets alone are a literal path. | Appendix B (e): `app2/[id]/page.tsx` expands to itself (was a character-class sibling, or nothing). Test: `test_bracket_only_touches_expand_as_literal_paths` |
| F8 | One helper, `_diff_inputs`, feeds the reviewer and the validator payloads: the diff and path list, or the `SKIPPED` notice with the `Touches:` files. | Appendix C: the validator payload in a non-git tree carries `- Diff: SKIPPED — …` and `- Touches: …` (carried nothing). Test: `test_validator_payload_names_the_skipped_diff` |
| F9 | review-protocol.md says a missing `Read` is refused — the schema's actual requirement for a reviewer. | The claim about `Grep`/`Glob` is gone; `digest_schema.py` is unchanged. |
| F10 | The last-key rule is stated in shared-protocol.md § Digest validation, next to the free-text key in the four briefs, and in run.md § Digests. | Six documents state it (was none); the schema's refusal is unchanged. |
| F11 | sizing.md no longer calls `none` off-vocabulary; it names no surface, as run.md § Headers says. | — |
| F12 | SKILL.md and the factory.py module docstring say `notes/T###.md` is append-only for the builder (its own task id) and the session. | Agrees with run.md § The engine. |
| F13 | `_parse_test_cases` strips whitespace before the dash. | Appendix B (f): `no browser automation` for both dash forms (was doubled). Test: `test_manual_proof_reason_strips_its_separator` |
| F14 | The builder brief reads tech.md at full tier only. | — |
| F15 | The `tools/brief_grammar.py` citation is gone from model-assignment.md and from run.md § Roles (a second copy the finding did not list). | No file under the skill cites it. |
| F16 | `HUMAN_GATES` is dropped — the generated station table is the record of every gate. `REVIEW_VERDICTS` and `VALIDATE_VERDICTS` are bound once in factory.py and the validator grammar's verdict kind is built from the latter in digest_schema.py; `DIGEST_ROLES` pins the schema's role tables at import. No verdict literal remains in `compute_review_verdict`, `compute_stations` or `cmd_review_verdict`. | Appendix C: each surviving constant has an engine or schema reader (was none). Tests: the extended `test_contract_constants`, `test_role_tables_and_verdict_kind_are_the_contract` |
| F17 | `skill_dogfood_targets` has a `spec-factory` branch: a factory spec dir is one whose spec.md carries the parser-exact `**Checks**:` header — `**Tier**` is not a discriminator, three sibling templates carry it — gated by the skill's own `check.py`. | Appendix C: a factory-shaped dir becomes a target and a non-factory one does not (was `[]` for both). Test: `test_spec_factory_dogfood_targets_are_factory_spec_dirs` |

### Gates

- `skills/spec-factory/tests/run.sh`: 63 tests (48 before), green on Python 3.14 and 3.10.
- `tools/tests`: 310 tests green — 267 across the nineteen other files on 3.14, and `test_sync.py`'s 43 run serially (569 s).
- `python3 tools/drift-check.py`: OK on 3.14 and 3.10. `python3 -m compileall -q skills tools`: clean on 3.10.
- The root personas were regenerated with `tools/agent-defs.py` and are byte-identical to their briefs.

### Calls made beyond the letter of the findings

- **F1 refuses on any open target**, not only on every one: a round still being built on one task never gets a second open round stacked beside it. The playbooks now say that the N passed to `payload --attempt` and `wave done --round` is the open marker's number.
- **F4 goes further than the suggested regex**, which was single-line and would still have missed the seven shipped placeholders that wrap onto a second line. It also names the offending token, so a false positive is actionable. Known limit: element names and URL schemes are recognized in lowercase only. Case-insensitive matching was tried and reverted — the templates ship `<Area>` and `<Main control, …>`, which are the `area` and `main` elements in another case, so no case rule can tell them from markup.
- **F9 was fixed in the document, not the schema.** A reviewer without `Grep` or `Glob` can still read the diff; the handshake refuses what voids the artifact.
- **F17 reads tolerantly** (`errors="replace"`): the header match is ASCII, and a strict read would have carried the F3 failure class into the grader.

### Left as designed

- `digest_schema.py` raises at import when its tables drift from `contract.DIGEST_ROLES` — loud at startup beats a wrong verdict inside a verb.
- `_atomic_write` reads the umask by setting it to 0 and restoring it; the CLI is single-threaded.
- A rework whose requested round is open on an unstruck task that is not a target neither refuses nor bumps. It takes a session that records a review before build finishes, and no task can end up with two open rounds.

### Outside this review, observed while gating

`tools/tests/test_sync.py` fans its cases out one worker per CPU. On a 10-core machine the nine full-install cases starve each other past their 300 s limit — nine `TimeoutExpired` errors on the untouched tree — while one full `tools/sync.sh` alone finishes in 119 s and the same 43 cases pass serially. Not a product defect, and not addressed here.

## Appendix C — `verify-c.sh` (F8, F9, F10, F16, F17, and the document facts)

Appendix A and B cover F1–F7 and F13. This script covers the rest: the
validator payload when the diff is skipped (F8), the reviewer tool
requirement (F9), the last-key rule (F10), the readers of the four
vocabulary constants (F16), and the document facts F11, F12, F14 and F15.
F17 needs a discriminating check — with no live factory spec in this
repository `skill_dogfood` prints the same message whether or not a
mapping exists — so it builds a temporary root holding one factory-shaped
spec dir and one that is not. Its last section is the other half of F4:
the same scaffold as Appendix B, filled only where the old gate could see.

Save as `verify-c.sh` and run from the repository root: `bash verify-c.sh`.
Writes nothing inside the repository.

```bash
#!/usr/bin/env bash
# Repros for the findings Appendix A/B do not cover: F8, F9, F10, F16
# (engine + schema) and the doc facts F11, F12, F14, F15, plus a
# discriminating check for F17 (tools/grade.py).
# Run from the repository root:  bash <this>.sh
# Writes nothing inside the repository.
set -u
SKILL=skills/spec-factory
S=$SKILL/scripts
T=$(mktemp -d "${TMPDIR:-/tmp}/sf-p3-XXXXXX")
export PYTHONDONTWRITEBYTECODE=1

echo "=== F8: validator payload when the diff is SKIPPED (non-git scratch dir)"
python3 - "$T" <<'EOF'
import shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path("skills/spec-factory/tests").resolve()))
import _fixture
fx = _fixture.make_repo()
shutil.copytree(fx.spec_dir, Path(sys.argv[1]) / "specs" / "demo")
shutil.rmtree(fx.root)
EOF
(cd "$T" && python3 "$OLDPWD/$S/factory.py" review diff specs/demo | sed 's/^/    /')
(cd "$T" && python3 "$OLDPWD/$S/factory.py" payload specs/demo --role factory-validator \
    | grep -n -i 'diff\|paths\|SKIPPED\|Touches' | sed 's/^/    /'; echo "    grep exit=${PIPESTATUS[1]} (1 = no SKIPPED notice in the payload)")

echo
echo "=== F9: reviewer reporting Read only --require-tools (protocol says Read, Grep, or Glob is refused)"
printf 'tools: Read\ndigest: lens code · BLOCK 0 · WARN 0 · NIT 0\n' \
    | python3 "$S/digest_schema.py" validate reviewer code --require-tools | sed 's/^/    /'
echo "    exit=${PIPESTATUS[1]}"
echo "    protocol sentence:"; grep -n "missing \`Read\`, \`Grep\`" "$SKILL/protocol/review-protocol.md" | sed 's/^/    /'

echo
echo "=== F10: a last key holding the separator is refused; do the shared rules say so?"
printf 'tools: Read, Grep, Glob, Bash, Write, Edit\ndigest: task T001 · status implemented · files 1 · commit-line none · deviation none · note cmd red · fixed in src/a.py\n' \
    | python3 "$S/digest_schema.py" validate builder | sed 's/^/    /'
echo "    exit=${PIPESTATUS[1]}"
echo "    last-key / separator rule stated in:"
for f in protocol/shared-protocol.md agents/factory-builder.md agents/factory-validator.md \
         agents/factory-spec-writer.md agents/factory-test-writer.md contracts/run.md; do
    n=$(grep -c -i "last key" "$SKILL/$f")
    echo "      $f: $n line(s) mention 'last key'"
done

echo
echo "=== F16: readers of the four vocabulary constants (outside scripts/contract.py)"
for c in HUMAN_GATES REVIEW_VERDICTS VALIDATE_VERDICTS DIGEST_ROLES; do
    echo "    $c: $(grep -rl "$c" --include='*.py' skills/spec-factory | grep -v 'scripts/contract.py' | tr '\n' ' ')"
done

echo
echo "=== F17: grade.py -- spec-factory mapping (discriminating: a factory-shaped spec dir must become a target)"
python3 - <<'EOF' | sed 's/^/    /'
import shutil, sys, tempfile
from pathlib import Path
root = Path(tempfile.mkdtemp(prefix="sf-grade-"))
sys.path.insert(0, "tools")
import grade
(root / "skills" / "spec-factory" / "scripts").mkdir(parents=True)
shutil.copy("skills/spec-factory/scripts/check.py", root / "skills" / "spec-factory" / "scripts")
for name, extra in (("factory-demo", "**Tier**: tiny\n**Checks**: `true`\n"), ("legacy-spec", "**Tier**: tiny\n")):
    d = root / "specs" / name
    d.mkdir(parents=True)
    (d / "spec.md").write_text("# Spec: x\n\n**Status**: draft\n" + extra)
grade.ROOT, grade.SKILLS_DIR = root, root / "skills"
targets = grade.skill_dogfood_targets("spec-factory")
print("targets:", [t[0] for t in targets] or "[]  <- unmapped")
print("skill_dogfood('spec-factory'):", grade.skill_dogfood("spec-factory"))
shutil.rmtree(root)
EOF

echo
echo "=== F11: sizing.md calls the accepted surface value off-vocabulary"
grep -n "or \`none\`" "$SKILL/references/sizing.md" | sed 's/^/    /'
echo "    docstate accepts none: $(grep -n 'surfaces == \["none"\]' "$S/docstate.py")"

echo
echo "=== F12: who writes notes/T###.md"
grep -n "notes/T###.md\`" "$SKILL/SKILL.md" | sed 's/^/    /'
grep -n "notes/\` is append-only" "$SKILL/contracts/run.md" | sed 's/^/    /'
grep -n "notes/T###.md" "$SKILL/agents/factory-builder.md" | sed 's/^/    /'

echo
echo "=== F14: builder brief reads tech.md unconditionally (tiny tier has none)"
grep -n "tech.md's design" "$SKILL/agents/factory-builder.md" | sed 's/^/    /'
grep -n "no tech.md" "$SKILL/contracts/run.md" | sed 's/^/    /'

echo
echo "=== F15: skill docs citing tools/brief_grammar.py, which does not ship inside the skill"
grep -rn "tools/brief_grammar.py" "$SKILL" | grep -v "^$SKILL/scripts" | sed 's/^/    /'
echo "    ships inside the skill? $([ -e "$SKILL/tools/brief_grammar.py" ] && echo yes || echo NO)"

echo
echo "=== F4b: a scaffold filled ONLY where the old gate could see (Appendix B's scaffold before the fix)"
python3 - "$T" <<'EOF' | sed 's/^/    /'
import re, subprocess, sys
from pathlib import Path
T = Path("skills/spec-factory/templates")
spec = Path(sys.argv[1]) / "specs" / "legacy"
spec.mkdir(parents=True)
legacy = re.compile(r"(?<!\w)<[a-z][a-z -]{2,}>")   # the pre-fix gate
for name in ("intent.md", "spec.md", "tech.md", "tests.md", "tasks.md", "ux.md"):
    t = (T / name).read_text(encoding="utf-8")
    t = t.replace("<version @ sha>", "1.0 @ abcdef1234")
    t = t.replace("<repo check command>", "true").replace("<command>", "true")
    t = t.replace("<path-a>", "src/a.py").replace("<path-b>", "src/b.py")
    t = t.replace("**Status**: draft", "**Status**: approved")
    (spec / name).write_text(legacy.sub("filled", t), encoding="utf-8")
for args in (["--intent-only"], []):
    p = subprocess.run([sys.executable, "skills/spec-factory/scripts/check.py",
                        str(spec), *args], capture_output=True, text=True)
    print(f"check.py {' '.join(args) or '(intent + contract)'}: exit {p.returncode}")
    for line in p.stdout.strip().splitlines()[:2]:
        print("    " + line[:170])
EOF

rm -rf "$T"
```
