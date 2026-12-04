# Station: spec

Author the spec contract from `specs/<name>/intent.md`, verify it with
`scripts/check.py --contract-only`, stop for the human confirm gate, and
on explicit user yes approve and lock it. `contracts/run.md` arbitrates.

## Entry and done conditions

- **Enter when**: `discover` is `done` and `scripts/factory.py next <spec>`
  prints `spec — READY`, `spec — AWAITING HUMAN (confirm spec)`, or
  `spec — blocked — contract drift since approval`.
- **Done when**: `specs/<name>/spec.md` carries `**Status**: approved` (or
  `done`) AND `specs/<name>/contract.lock.json` exists with a fingerprint
  matching the current contract.

## What the session does itself

1. Read `specs/<name>/intent.md` and consult `references/sizing.md` to
   confirm `**Tier**` (`tiny` or `full`), `**Risk**` (`low | medium |
   high`), `**Surfaces**` (optional subset of `ui cli api auth data deps
   secrets crypto`), `**Checks**` (the repo's own check command or
   `none — <why>`), and whether `ux.md` is warranted.
2. **Author the contract through the two writer roles** (preserving the
   blind-tester rule: `factory-test-writer` is blind to `tech.md` and
   `tasks.md`). At full tier the contract is authored in three passes
   (`contracts/run.md` § Roles):
   - **Full tier**:
     1. Spawn `factory-spec-writer` to write `spec.md` (from
        `templates/spec.md`) and optional `ux.md` (from `templates/ux.md`
        when warranted). Validate its digest at the `- Digest file:` path
        its payload names under `runs/digests/`.
     2. In ONE wave, spawn `factory-spec-writer` to write `tech.md` (from
        `templates/tech.md`, grounded verbatim in repo `§ Code state`) and
        `factory-test-writer` to author `tests.md` (from
        `templates/tests.md`, business-language Given/When/Then and
        runnable `Proof:` commands) — each reading `spec.md` and `ux.md`
        alone, so no design exists yet to shape the tests. The test-writer
        is never given `tech.md` or `tasks.md` and assigns `TC-001`
        onward itself. Validate both digests.
     3. Once `tests.md` exists, spawn `factory-spec-writer` to author
        `tasks.md` (from `templates/tasks.md`, burndown-free) wiring every
        `TC-###` in `tests.md` to exactly one owning task's `Proves:` line
        and citing existing requirements and `Touches:` paths. Validate
        its digest.
   - **Tiny tier**:
     1. Spawn `factory-spec-writer` to write `spec.md` (from
        `templates/spec-tiny.md`, carrying `**Tier**: tiny` and `## Tasks`).
        Validate its digest.
     2. When the spec warrants tests, spawn `factory-test-writer` reading
        only the requirement sections of `spec.md` (and `ux.md` if present)
        to write `## Tests`, and validate its digest. `## Tasks` belongs to
        `factory-spec-writer`: once `## Tests` exists, have it wire every
        `TC-###` to exactly one owning task's `Proves:` line (the tiny-tier
        form of pass 3), and validate that digest too.
3. Validate every writer's digest at the `- Digest file:` path its payload
   names under `runs/digests/`, before reading its summary:
   - `scripts/digest_schema.py validate spec-writer <file> --require-tools`
   - `scripts/digest_schema.py validate test-writer <file> --require-tools`
   Exit 1 (malformed) or exit 3 (tools short) is a refusal: re-spawn the
   role fresh.
4. Run `scripts/check.py <spec> --contract-only`. If it exits non-zero,
   feed the exact problem list back to `factory-spec-writer` (or
   `factory-test-writer` for TC defects), re-validate the digest, and repeat
   until `check.py --contract-only` exits 0.
5. Run `scripts/factory.py next <spec>`. It must now report
   `spec — AWAITING HUMAN (confirm spec)`.
6. **Present the confirm summary and stop**:
   - Tier, Type, Risk, Surfaces, and the exact `**Checks**:` command
   - Requirements (`FR-###` / `NFR-###`) and scope boundaries
   - Task count, dependency chains, and `Touches:` footprint
   - Test case count (including any `MANUAL` proofs) and any `ungrounded`
     or `untestable` notes from the writer digests
   Ask explicitly for confirmation to approve and lock the contract, then
   **end the turn**.
7. **On the user's explicit yes**:
   - Edit `specs/<name>/spec.md` to set `**Status**: approved` — the
     status first, then the lock (`lock` exits 4 unless it is already
     written).
   - Run `scripts/factory.py lock <spec>` (writes `contract.lock.json` and
     a `lock` ledger row). `lock` refuses to overwrite an existing lock —
     that path is the drift handling in step 8.
   - Run `scripts/factory.py next <spec>` to confirm `spec` is `done` and
     `build` is `READY`.
8. **If blocked on contract drift** (`blocked — contract drift since
   approval`): never silently re-lock. Show the diff between the approved
   contract and the current files, and ask the user whether to revert the
   unintended change or re-approve the updated contract. To re-approve on
   explicit user yes: keep `**Status**: approved` in `spec.md` (the
   fingerprint never reads it), verify the updated contract itself with
   `scripts/check.py <spec>` (`--contract-only` fails on the drift itself
   until re-locked), then run `scripts/factory.py lock <spec> --relock` —
   `lock` refuses to overwrite an existing lock, and `--relock` is passed
   only on the user's explicit yes after a ruling changed the contract.

## What it spawns

- **`factory-spec-writer`** (`agents/factory-spec-writer.md` — `standard` /
  `high`; writes the contract files and writes its digest to
  `runs/digests/` as its final action).
  - Payload: `scripts/factory.py payload <spec> --role factory-spec-writer`
    plus brief body when unregistered, `protocol/shared-protocol.md`,
    spec dir, repo root, `intent.md`, templates, and any `check.py` repair
    errors. Apply `references/model-assignment.md`.
- **`factory-test-writer`** (`agents/factory-test-writer.md` — `standard` /
  `high`; writes `tests.md` or `## Tests` only, blind to `tech.md` and
  `tasks.md`, writes its digest to `runs/digests/` as its final action).
  - Payload: `scripts/factory.py payload <spec> --role factory-test-writer`
    plus brief body when unregistered, `protocol/shared-protocol.md`,
    spec dir, repo root, and `spec.md` (plus `ux.md` if present). Apply
    `references/model-assignment.md`.

## Engine verbs (in order)

1. `scripts/factory.py next <spec>`
2. `scripts/factory.py payload <spec> --role factory-spec-writer`
   (pass 1: `spec.md`, `ux.md`) and
   `scripts/digest_schema.py validate spec-writer <file> --require-tools`
3. *(full tier pass 2, one wave)*
   `scripts/factory.py payload <spec> --role factory-spec-writer`
   (`tech.md`) and
   `scripts/factory.py payload <spec> --role factory-test-writer`
   (`tests.md`), each digest validated with the `spec-writer` and
   `test-writer` variants of `scripts/digest_schema.py validate`
4. *(full tier pass 3, once `tests.md` exists)*
   `scripts/factory.py payload <spec> --role factory-spec-writer`
   (`tasks.md`) and
   `scripts/digest_schema.py validate spec-writer <file> --require-tools`
5. `scripts/check.py <spec> --contract-only`
6. `scripts/factory.py next <spec>` (must park at `AWAITING HUMAN (confirm spec)`)
7. *(only after explicit user yes and session sets `**Status**: approved`)*
   `scripts/factory.py lock <spec>`
8. `scripts/factory.py next <spec>`

## What it records

- Writers create the tier's contract files (`spec.md`, plus `tech.md`,
  `tasks.md`, `tests.md`, optional `ux.md` at full tier) and write their
  digests to `runs/digests/`.
- Session sets `**Status**: approved` in `spec.md` only on explicit user
  yes.
- Engine (`lock`) writes `specs/<name>/contract.lock.json` and appends a
  `lock` row to `runs/ledger.jsonl`.

## Human stop

- `AWAITING HUMAN (confirm spec)` whenever `**Status**: draft` and
  `scripts/check.py <spec> --contract-only` exits 0 — never auto-approve.
- `blocked — contract drift since approval` whenever an approved contract
  no longer matches `contract.lock.json`.

## Resume

Run `scripts/factory.py next <spec>`.
- If `READY`: run `scripts/check.py <spec> --contract-only` to see what is
  missing or failing, then spawn only the writer(s) needed to complete or
  repair it.
- If `AWAITING HUMAN (confirm spec)`: present the contract summary and wait
  for explicit yes.
- If `blocked`: present the contract drift and ask whether to revert or
  re-approve.
