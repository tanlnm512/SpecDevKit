# Station: build

Execute the approved contract's tasks in non-overlapping parallel waves,
validating every builder digest before moving any task marker. Also serves
fix rounds routed back from `review` or `validate`. `contracts/run.md`
arbitrates.

## Entry and done conditions

- **Enter when**: `spec` is `done` and `scripts/factory.py next <spec>`
  prints `build — READY` or `build — AWAITING HUMAN (...)`.
- **Done when**: every task in the status holder (`tasks.md` at full tier,
  `spec.md` at tiny tier) is `[x]`, struck, or `(implemented)` with no open
  fix round (`(fix n/3)` without `(fixed n/3)`) and no `(in-progress)`.

## What the session does itself

1. Verify ledger integrity with `scripts/factory.py ledger verify <spec>`
   whenever resuming an interrupted run (every writing engine verb also
   verifies the chain and exits 1 without writing if broken).
2. Plan the next wave with `scripts/factory.py wave plan <spec>`.
   - Admits up to `WAVE_WIDTH` (5) candidates in ID order whose
     `(after T###)` prerequisites are `(implemented)` or `[x]` and whose
     `Touches:` path sets intersect no already-admitted task.
   - Deferred tasks print
     `deferred: T### (after T### | overlaps T### | wave full)`; blocked tasks
     print `blocked: T###`.
3. For every admitted task in the wave, claim it BEFORE spawning:
   `scripts/factory.py wave claim <spec> --task T###`
   (writes `(in-progress)` in the status holder and appends a `wave` ledger
   row).
4. Emit a fresh, self-contained payload for each admitted task:
   `scripts/factory.py payload <spec> --role factory-builder --task T### [--attempt N]`
   - Pass `--attempt N` whenever the task carries an open `(fix n/3)`
     marker — N is that marker's number, which `review rework` printed
     and which can differ from the review attempt that opened it. On
     `N = 3` (`MAX_ATTEMPTS`), the engine emits `- Model step: step-up`
     (`references/model-assignment.md`).
   - Confirm the payload carries the task entry verbatim, the `Proof:`
     commands it owns, and (for fix rounds) the open `BLOCK` findings
     from the round that opened it verbatim, plus the accumulated
     `notes/T###.md` evidence under `### Fix-round evidence` when that
     file exists.
5. Spawn the wave — one fresh `factory-builder` per admitted task, in one
   parallel batch (at most 5 spawns). Apply each payload's Model step and
   Reasoning effort per `references/model-assignment.md`. Builders never
   commit, never push, and never spawn subagents.
6. As builders finish, locate each builder's digest at the
   `- Digest file:` path its payload names under `runs/digests/`
   (`builder-T###-a<N>.md`; its final action).
   - For a fix round, append the round's evidence to
     `specs/<name>/notes/T###.md` (the open findings, what the builder
     tried, what passed or failed — appended, never rewritten).
   - Record completion through the engine:
     `scripts/factory.py wave done <spec> --task T### --digest <file> [--round N]`
     (pass `--round N` for a fix round, with N the number of the task's
     open `(fix N/3)` marker, so `(fixed N/3)` is written beside
     `(implemented)`).
   - **Digest refusal (exit 1 malformed, exit 3 tools short)**: never count
     this as a fix round and never move a task marker manually. Re-spawn the
     builder (or have it emit a valid digest with required tools) while the
     task stays `(in-progress)`.
   - **Blocked task**: if a valid digest reports `status blocked:<why>`,
     stop after recording — do not silently reopen or work around it; let
     `next` surface `AWAITING HUMAN`.
   - **Builder dispute / deviation**: if a valid digest reports
     `deviation: spec-defect:<why>` or `deviation: scope:<paths>`, preserve
     it verbatim in the recorded digest; `factory-validator` adjudicates
     every deviation at `validate`.
7. Never tick `[x]` in `build` and never make a git commit here.
8. Re-run `scripts/factory.py next <spec>`. While `build` remains `READY`,
   repeat from step 2 until `build` is `done` (advancing to `review`) or
   stops at `AWAITING HUMAN`.

## What it spawns

- **`factory-builder`** (`agents/factory-builder.md` — `standard` / `high`;
  steps up to `step-up` / `high` on `--attempt 3`, `MAX_ATTEMPTS`).
  - Write-capable (`Read, Grep, Glob, Bash, Write, Edit`); writes only its
    task's code/tests and its final digest under `runs/digests/`.
  - Payload: `scripts/factory.py payload <spec> --role factory-builder
    --task T### [--attempt N]`, plus brief body when unregistered and
    `protocol/shared-protocol.md` (inlined verbatim if subagents cannot read
    files).

## Engine verbs (in order)

1. `scripts/factory.py next <spec>`
2. `scripts/factory.py wave plan <spec>`
3. `scripts/factory.py wave claim <spec> --task T###` (per admitted task)
4. `scripts/factory.py payload <spec> --role factory-builder --task T### [--attempt N]` (per admitted task)
5. `scripts/factory.py wave done <spec> --task T### --digest <file> [--round N]` (per finished task)
6. *(only on human ruling or settled interruption)*
   `scripts/factory.py wave reopen <spec> --task T###`
7. `scripts/factory.py next <spec>`

## What it records

- Builders write code and tests in the repo and their final digest in
  `runs/digests/`.
- Engine writes `(in-progress)`, `(implemented)`, `(blocked)`, and
  `(fixed n/3)` markers in the status holder and appends `wave` rows to
  `runs/ledger.jsonl`.
- Session appends fix-round evidence to `specs/<name>/notes/T###.md`.

## Human stop

- Any task carrying `(blocked)` → `AWAITING HUMAN` naming the task. Show the
  builder's `blocked:<why>` reason and wait for the user to rule (unblock
  via `wave reopen`, revise the contract, or strike the task with a `D-###`
  decision).
- Any task stranded `(in-progress)` when `wave plan` admits nothing →
  `AWAITING HUMAN` naming the task. Show working-tree changes and any
  digest on disk, and wait for the user's ruling before running
  `wave reopen` or `wave done`.
- A broken ledger (`ledger verify` exits 1) stops the line immediately.

## Resume

Run `scripts/factory.py next <spec>` and
`scripts/factory.py wave plan <spec>`. Do not silently clear
`(in-progress)` or `(blocked)` markers: settle stranded `(in-progress)`
tasks explicitly (record an already-complete valid digest with `wave done`,
or clear with `wave reopen --task T###` after checking with the user). Open
`(fix n/3)` counts survive resume unchanged; continue planning waves until
`build` is `done`.
