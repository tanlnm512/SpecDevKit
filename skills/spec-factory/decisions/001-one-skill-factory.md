# D-001: One-skill factory — five doc-state stations, fingerprint lock, capped review loop

## Context

SpecDevKit ships seven standalone skills covering discovery, intake,
authoring, execution, code review, shipping, and release. Running a new
feature end to end across `spec-discover`, `spec-define`, `spec-design`,
`spec-build`, and `spec-review` works for teams that want separate entry
points per phase, but it multiplies skill-switching boundaries, carries a
seven-file docset with a maintained burndown table and SSH-signed approval
freeze, and leaves no single doc-state engine connecting idea grilling,
contract authoring, parallel wave builds, lens review rework, and closing
validation.

We wanted a single, self-contained skill for new end-to-end work from raw
idea to one verified local commit — with every state transition derived
purely from files under `specs/<name>/`, lazy-loaded per-station
playbooks, strict digest validation, and deterministic rework and
escalation bounds — without disrupting users or pipelines built on the
existing seven skills.

## Decision

1. **One skill with five stations serves new work.** `spec-factory`
   (`/spec-factory`) runs one loop over five ordered stations:
   `discover ──▶ spec ──▶ build ──▶ review ──▶ validate ──▶ done`. Doc
   state under `specs/<name>/` is the sole source of truth, driven by
   `scripts/factory.py` and an append-only, hash-chained
   `runs/ledger.jsonl`.
2. **The seven existing skills stay shipped and untouched.**
   `spec-discover`, `spec-define`, `spec-design`, `spec-build`,
   `spec-review`, `spec-ship`, and `spec-release` remain intact. Outward
   actions stay where they already live: `/spec-ship` owns push and PRs,
   `/spec-release` owns tagging and publishing, and `/spec-review` owns
   reviewing ad-hoc diffs or PRs with no spec.
3. **Doc names diverge from `spec-design`'s docset on purpose.** At full
   tier, `spec-factory` uses `intent.md`, `spec.md`, `tech.md`, `tasks.md`,
   `tests.md`, and optional `ux.md` (with no `plan.md` and no `## Burndown`
   table in `tasks.md`; `Tier: tiny` keeps `## Tasks` and optional
   `## Tests` inline in `spec.md`). The shorter, pluralized file names and
   burndown-free task grammar match the factory engine directly rather than
   inheriting legacy multi-skill filenames.
4. **Approval is a fingerprint lock, not an SSH signature.** Recorded
   divergence from `spec-design`'s signed approval freeze (C-05): on the
   user's explicit confirmation, the session sets `**Status**: approved` in
   `spec.md` and runs `scripts/factory.py lock <spec>`, which writes a
   deterministic SHA-256 contract fingerprint to `contract.lock.json` and
   appends a `lock` row to `runs/ledger.jsonl`. Any post-approval edit to
   the contract fails `lock` / `check.py --contract-only` as
   `contract drift since approval`.
5. **The commit gate stays human.** Agents never commit or push. Even after
   all mechanical gates pass and `factory-validator` returns `APPROVE`,
   `validate` parks at `AWAITING HUMAN (commit)` until the user explicitly
   approves the delivery summary; only then does the session tick `[x]`,
   set `**Status**: done`, make the single local commit, and record
   `**Delivered**: commit @ <sha>` in the status holder.
6. **Review attempts cap at 3 with a same-signature circuit breaker.**
   `MAX_ATTEMPTS` is 3. Each attempt runs the full selected reviewer panel
   fresh (`code` always, plus `security`, `ux`, `ui` by surfaces, diff
   paths, or `Risk: high`). A finding signature is
   `sha256(path + ":" + rule)[:16]` (line-independent so moving lines does
   not evade the breaker). If any `BLOCK` signature repeats from attempt
   N−1, `review verdict` returns `stuck` immediately; an open `BLOCK` at
   attempt 3 returns `exhausted`. Both stop at `AWAITING HUMAN`. On attempt
   3 (`MAX_ATTEMPTS`), `factory-builder` runs one model step up. Lifting
   the cap (`--override`) or withdrawing a finding (`review resolve`)
   requires explicit user ruling.
7. **Builder disputes ride the digest as a deviation and the validator
   adjudicates.** A builder that believes a review finding or contract
   requirement is wrong does not silently work around it: it lands what it
   can and records `deviation: spec-defect:<why>` in its validated digest.
   `factory-validator` reads every recorded deviation and adjudicates it
   before returning `APPROVE`, `ESCALATE_HUMAN`, or `REWORK`.

## Consequences

- **Simpler end-to-end execution**: one router command, one state engine,
  and one `specs/<name>/` directory cover idea-to-commit work without
  cross-skill ceremony, while existing users keep all seven original skills
  unchanged.
- **No SSH key setup required for approval locking**: `contract.lock.json`
  catches contract drift mechanically in any environment, including
  keyless containers and CI scratch repos. The trade-off is that the lock
  proves contract integrity after recording rather than cryptographic human
  identity; keeping the confirm gate human and chaining every write in
  `runs/ledger.jsonl` mitigates tampering.
- **Docsets are not byte-interchangeable with `spec-design` / `spec-build`**:
  because `tech.md`, `tasks.md`, `tests.md`, `ux.md`, and
  `contract.lock.json` differ from `spec-design`'s docset, hand-off from
  `spec-factory` to `/spec-ship` is tracked as an open item
  (`observations/open-items.md`) until verified end to end.
- **Bounded rework with honest escalation**: the 3-attempt cap and
  same-signature breaker stop infinite builder-reviewer loops early while
  giving builders a clean dispute channel (`deviation: spec-defect:<why>`)
  audited by `factory-validator` instead of silent workarounds.
