# Station: review

Run a fresh panel of lens reviewers over the uncommitted working-tree diff,
record validated digests, and either advance to `validate`, route open
`BLOCK` findings back to `build`, or escalate to the user on a repeated
signature or exhausted attempt cap. `contracts/run.md` arbitrates.

## Entry and done conditions

- **Enter when**: `build` is `done` and `scripts/factory.py next <spec>`
  prints `review — READY` or `review — AWAITING HUMAN (review stuck |
  review exhausted)`.
- **Done when**: `scripts/factory.py review verdict <spec>` prints `clean`
  (exit 0).

## What the session does itself

1. Determine the attempt number `N` (1 on the first review pass; increments
   by 1 after each rework cycle, capped at `MAX_ATTEMPTS` = 3 unless the
   user explicitly authorized `--override`).
2. Generate the review diff:
   `scripts/factory.py review diff <spec>` (optionally `--base <rev>`,
   defaulting to the commit in `contract.lock.json`).
   - Writes `runs/review/diff.patch` (working-tree diff plus untracked
     files in full under `=== untracked: <path> ===`) and
     `runs/review/paths.txt`.
   - The spec's own directory is never part of the diff — the contract
     is what the change is read against, not the change; `review diff`
     excludes it entirely.
   - If git is unavailable or the base does not resolve (`SKIPPED`), note
     this explicitly in each reviewer ask so reviewers read the files named
     by tasks' `Touches:` lines directly.
3. Select the review panel — after the diff, so the plan reads this
   round's changed paths, the same ones the verdict checks against:
   `scripts/factory.py review plan <spec> --explain`
   - Always ordered `code`, `security`, `ux`, `ui`; never empty (`code`
     always runs).
   - `Risk: high` selects all four with reason `risk: high`; otherwise
     surfaces and diff paths select `security`, `ux`, and `ui` (`.md` paths
     select nothing).
4. Build one fresh payload per selected reviewer:
   `scripts/factory.py payload <spec> --role <reviewer-role> --attempt N`
   where `<reviewer-role>` is the matching role from
   `factory-reviewer-code`, `factory-reviewer-security`,
   `factory-reviewer-ux`, or `factory-reviewer-ui`.
5. Spawn **one wave of fresh reviewers** in parallel (at most 5 per
   message; up to 4 lenses). Every selected reviewer re-runs on every
   attempt — a fix can open a new door. Apply
   `references/model-assignment.md` (`code` and `security` run `step-up` /
   `high`; `ux` and `ui` run `standard` / `high`).
6. Reviewers are read-only and write nothing to disk. Save each reviewer's
   verbatim reply to a digest file of its own outside `runs/`, then record
   it through the engine (which validates the digest and keeps a verbatim
   copy under `runs/digests/`):
   `scripts/factory.py review record <spec> --attempt N --reviewer <lens> --digest <file>`
   - **Digest refusal (exit 1 malformed, exit 3 tools short)**: never count
     as a fix round. Re-spawn that reviewer fresh until it returns a valid
     digest whose `BLOCK` / `WARN` / `NIT` counts match its listed findings.
7. Compute the verdict:
   `scripts/factory.py review verdict <spec>`
   - `incomplete` (exit 1 — a reviewer `review plan` selected has no
     digest in attempt N): record the missing reviewers' digests, then
     compute the verdict again.
   - `clean` (exit 0 — zero open `BLOCK` findings in attempt N): `review`
     is `done`; run `scripts/factory.py next <spec>` to advance to
     `validate`.
   - `rework` (exit 1 — open `BLOCK` and `N < 3`): before acting,
     `state` reads `review: READY — <n> open BLOCK(s) in round <N> — run
     review rework --attempt <N>`. Run `scripts/factory.py review rework
     <spec> --attempt N`: it writes `(fix n/3)` on every unstruck task
     whose `Touches:` path set covers an open `BLOCK` path (on every
     unstruck task when none covers it). n is the attempt unless a
     target already carries that round — the one a validator `REWORK`
     opened as attempt N before N was recorded — in which case it is
     the next number no target carries; the verb prints the number it
     opened, and refuses (exit 4, nothing written) when no unstruck task
     remains or the round is already open on a target. It marks the
     round `rework: true` in `runs/review.json` and voids any recorded
     validator verdict — `build` is READY again. Run
     `scripts/factory.py next <spec>` — the line routes back to
     `build — READY` with the open findings and the accumulated
     `notes/T###.md` evidence passed verbatim in the next builder
     payloads. Once each fix lands (`wave done --task T###
     --digest <file> --round n`, the open marker's number), the reason
     reads `round N sent back and built — ready for review attempt N+1`,
     and the next pass re-runs every selected reviewer as attempt N+1.
   - `stuck` (exit 1 — a `BLOCK` signature
     `sha256(path + ":" + rule)[:16]` from attempt N was also open in
     attempt N−1): **stop for the human** (`AWAITING HUMAN (review stuck)`).
   - `exhausted` (exit 1 — open `BLOCK` at `N = 3`): **stop for the human**
     (`AWAITING HUMAN (review exhausted)`).
8. **At a human stop (`stuck` or `exhausted`)**:
   - Present every open `BLOCK` finding verbatim (finding ID, severity,
     `path:line`, rubric rule ID, description, and which repeated signature
     tripped `stuck` if applicable).
   - Ask the user to rule on each open finding or grant one override
     attempt, then **end the turn**.
   - On explicit user ruling:
     - To withdraw a finding:
       `scripts/factory.py review resolve <spec> --finding F-<…> --status rejected --why "<user's reason>"`,
       then re-run `scripts/factory.py review verdict <spec>` (recomputes
       from what stays open).
     - After a hand fix (on the user's say-so): record the SAME round
       again — every selected reviewer re-runs, and
       `scripts/factory.py review record <spec> --attempt N --reviewer <lens> --digest <file>`
       is repeated per reviewer; the ledger keeps every earlier record.
       Then re-run `scripts/factory.py review verdict <spec>`.
     - To authorize one more rework attempt past the cap (only on explicit
       user yes):
       `scripts/factory.py review rework <spec> --attempt N --override`,
       then run `scripts/factory.py next <spec>` to re-enter `build`.

## What it spawns

Selected subset of the four read-only reviewers (`Read, Grep, Glob`; write
nothing; never spawn subagents):

- `factory-reviewer-code` (`agents/factory-reviewer-code.md`, `step-up` /
  `high`, rubric `protocol/rubrics/code.md`) — always selected.
- `factory-reviewer-security` (`agents/factory-reviewer-security.md`,
  `step-up` / `high`, rubric `protocol/rubrics/security.md`).
- `factory-reviewer-ux` (`agents/factory-reviewer-ux.md`, `standard` /
  `high`, rubric `protocol/rubrics/ux.md`).
- `factory-reviewer-ui` (`agents/factory-reviewer-ui.md`, `standard` /
  `high`, rubric `protocol/rubrics/ui.md`).

Each payload comes from `scripts/factory.py payload` and carries the header
pair, `protocol/shared-protocol.md`, the lens rubric, spec dir, repo root,
`runs/review/diff.patch`, and `runs/review/paths.txt` (inlining protocol
and rubric byte-verbatim if subagents cannot read files).

## Engine verbs (in order)

1. `scripts/factory.py next <spec>`
2. `scripts/factory.py review diff <spec>`
3. `scripts/factory.py review plan <spec> --explain`
4. `scripts/factory.py payload <spec> --role <reviewer-role> --attempt N` (per selected lens)
5. `scripts/factory.py review record <spec> --attempt N --reviewer <lens> --digest <file>` (per selected lens)
6. `scripts/factory.py review verdict <spec>`
7. *(if `rework`)* `scripts/factory.py review rework <spec> --attempt N`
8. *(only on explicit user ruling)* `scripts/factory.py review resolve ...`,
   a same-round re-record through `scripts/factory.py review record`, or
   `scripts/factory.py review rework <spec> --attempt N --override`
9. `scripts/factory.py next <spec>`

## What it records

- Engine writes `runs/review/diff.patch`, `runs/review/paths.txt`,
  `runs/review.json`, validated digest copies in `runs/digests/`,
  `(fix n/3)` markers in the status holder, and `review` rows in
  `runs/ledger.jsonl`.
- Session writes nothing directly under `runs/` and never edits task
  markers.

## Human stop

- `AWAITING HUMAN (review stuck)` when a `BLOCK` signature repeats from
  attempt N−1.
- `AWAITING HUMAN (review exhausted)` when an open `BLOCK` remains at
  attempt 3 (`MAX_ATTEMPTS`).
Never pass `--override` or `review resolve` without the user's explicit
ruling.

## Resume

Run `scripts/factory.py next <spec>` and
`scripts/factory.py review verdict <spec>`.
- If `READY` (no review recorded yet, or `rework` finished in `build`):
  run the full selected review panel fresh for the next attempt.
- If `AWAITING HUMAN (review stuck | review exhausted)`: display the open
  findings from `runs/review.json` verbatim and wait for the user's ruling.
