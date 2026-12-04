# Station: validate

Run the four mechanical gates, spawn `factory-validator` to judge contract
fidelity, finding resolutions, and builder deviations, and on `APPROVE`
with green gates stop at the human commit gate before ticking, closing, and
making the one local commit. `contracts/run.md` arbitrates.

## Entry and done conditions

- **Enter when**: `review` is `done` (`clean`) and
  `scripts/factory.py next <spec>` prints `validate — READY` or
  `validate — AWAITING HUMAN (...)`.
- **Done when**: the status holder (`tasks.md` at full tier, `spec.md` at
  tiny tier) records `**Delivered**: commit @ <sha>` (or `commit @ -`
  without git).

## What the session does itself

1. **Read every embedded command before running it** — inspect
   `**Checks**:` in `specs/<name>/spec.md` and every `**Proof**:` command in
   `tests.md` (or `spec.md` `## Tests`) so nothing executes blind.
2. **Run mechanical gates first**:
   `scripts/factory.py gate run <spec>`
   Runs four gates in order and appends a `gate` ledger row:
   - `contract` — `scripts/check.py <spec>` exits 0 (`PASS` / `FAIL`; never
     `SKIPPED`).
   - `lock` — current contract fingerprint equals `contract.lock.json`
     (`PASS` / `FAIL`; never `SKIPPED`).
   - `checks` — `**Checks**:` command exits 0 from repo root (`PASS` /
     `FAIL` / `SKIPPED` when `none — <why>` is recorded).
   - `proofs` — every TC's `**Proof**:` command exits 0 (`PASS` / `FAIL` /
     `SKIPPED` when a TC is `MANUAL — <why>`).
   - **On `FAIL`**: never rulable. Stop and diagnose — if contract drifted,
     resolve drift in `spec`; if checks or proofs failed, route fixes
     through rework.
   - **On `SKIPPED`**: parks at `AWAITING HUMAN (gate <name> skipped)`.
     Present the skipped gate and its reason to the user and wait. Only on
     the user's explicit ruling run:
     `scripts/factory.py gate rule <spec> --gate <name> --ruling "<user's text>"`
     (turns `SKIPPED` into `RULED` and logs a `gate` ledger row). Gates are
     green only when zero rows are `FAIL` and zero rows are `SKIPPED`.
3. **Refresh diff if needed and spawn `factory-validator`**:
   - Ensure `runs/review/diff.patch` and `runs/review/paths.txt` match the
     current working tree (`scripts/factory.py review diff <spec>` if
     stale).
   - Emit payload:
     `scripts/factory.py payload <spec> --role factory-validator`
   - Spawn one fresh `factory-validator` (`step-up` / `high`, read-only),
     applying `references/model-assignment.md`. It evaluates the diff
     against the contract (over-build, drift, missing FR), verifies every
     finding was honestly resolved, and adjudicates every builder deviation
     (`deviation: spec-defect:<why>` or `scope:<paths>`).
4. **Record the validator's verdict**:
   Save the validator's verbatim reply to a digest file of its own outside
   `runs/` and run:
   `scripts/factory.py validate record <spec> --digest <file>`
   - **Digest refusal (exit 1 malformed, exit 3 tools short)**: re-spawn
     `factory-validator` fresh; never guess around a malformed digest.
   - **Handle the recorded verdict**:
     - `REWORK`: run
       `scripts/factory.py review rework <spec> --attempt <N+1>` — the
       engine records `awaiting_attempt` in `runs/review.json` and voids
       the recorded verdict, so `review` is READY again. Past
       `MAX_ATTEMPTS` the verb refuses (exit 4): stop at
       `AWAITING HUMAN (exhausted)` (`--override` only on explicit user
       yes). Otherwise run `scripts/factory.py next <spec>` to return to
       `build — READY`.
     - `ESCALATE_HUMAN`: run `scripts/factory.py next <spec>` — parks at
       `AWAITING HUMAN (validator escalated: <reasons>)`. Present the
       validator's reasons and any deviations verbatim and wait for the
       user's ruling.
     - `APPROVE` (with green gates): run `scripts/factory.py next <spec>` —
       parks at `AWAITING HUMAN (commit)`.
5. **Present the commit-gate delivery summary and stop** (never
   auto-satisfied):
   - The full gate table (`contract`, `lock`, `checks`, `proofs`, including
     any `RULED` rows with their ruling text)
   - Every review finding with its resolution or user ruling
   - Every builder deviation and `factory-validator`'s adjudication
   - The full list of files changed
   - Anything irreversible
   Ask explicitly for the user's yes to finalize and make the one local
   commit, then **end the turn**.
6. **Only on the user's explicit yes**:
   - Tick every unstruck task `- [x]` in the status holder (`tasks.md` at
     full tier, `spec.md` at tiny tier).
   - Set `**Status**: done` in `specs/<name>/spec.md`.
   - Make the **one local commit** (staging the spec's code and doc files
     by path — never unrelated changes or scratch files). Never push.
   - Record `**Delivered**: commit @ <sha>` (or `**Delivered**: commit @ -`
     without git) in the status holder's header block.
   - Run `scripts/factory.py next <spec>` to confirm the run is `done`.
   - Name optional outward next steps without invoking them:
     `/spec-ship <name>` (push and open a PR, on the user's yes) and
     `/spec-release` (tag and publish after merge).

## What it spawns

- **`factory-validator`** (`agents/factory-validator.md` — `step-up` /
  `high`, read-only: `Read, Grep, Glob`; writes nothing; never spawns
  subagents).
  - Payload: `scripts/factory.py payload <spec> --role factory-validator`,
    plus brief body when unregistered, `protocol/shared-protocol.md`
    (inlined verbatim if subagents cannot read files), spec dir, repo root,
    the gate table, diff file and path list, review findings and
    resolutions, and builder deviations.

## Engine verbs (in order)

1. `scripts/factory.py next <spec>`
2. `scripts/factory.py gate run <spec>`
3. *(if any gate row is `SKIPPED`, after explicit user ruling)*
   `scripts/factory.py gate rule <spec> --gate <name> --ruling "<text>"`
4. `scripts/factory.py payload <spec> --role factory-validator`
5. `scripts/factory.py validate record <spec> --digest <file>`
6. *(if verdict is `REWORK`)*
   `scripts/factory.py review rework <spec> --attempt <N+1>`
7. `scripts/factory.py next <spec>` (parks at `AWAITING HUMAN (commit)` when
   `APPROVE` and gates are green)
8. *(after explicit user yes, tick `[x]`, `Status: done`, one local commit,
   write `**Delivered**: commit @ <sha>`)* `scripts/factory.py next <spec>`

## What it records

- Engine writes `runs/validate.json`, validated digest copies in
  `runs/digests/`, and `gate` / `validate` rows in `runs/ledger.jsonl`.
- Session writes `[x]` ticks, `**Status**: done`, and
  `**Delivered**: commit @ <sha>` — all strictly after the user's explicit
  yes at the commit gate.

## Human stop

- `AWAITING HUMAN (gate <name> skipped)` — unruled `SKIPPED` gate row.
- `AWAITING HUMAN (validator escalated: <reasons>)` — `ESCALATE_HUMAN`
  verdict.
- `AWAITING HUMAN (exhausted)` — `REWORK` verdict past `MAX_ATTEMPTS`.
- `AWAITING HUMAN (commit)` — `APPROVE` with green gates waiting on
  explicit user yes before ticking, closing, or committing.

## Resume

Run `scripts/factory.py next <spec>`.
- If `READY`: read embedded commands, run `gate run`, and spawn
  `factory-validator`.
- If `AWAITING HUMAN (gate <name> skipped)`: show the skipped gate and wait
  for the user's ruling via `gate rule`.
- If `AWAITING HUMAN (validator escalated: ...)`: display the reasons from
  `runs/validate.json` and wait for the user's ruling.
- If `AWAITING HUMAN (commit)`: re-present the delivery summary and wait
  for the user's explicit yes.
