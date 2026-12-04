---
name: spec-factory
description: >-
  Run a feature, bugfix, or refactor from raw idea to one verified local
  commit through five doc-state stations: discover, spec, build, review, and
  validate. Use when asked to run the factory, /spec-factory <name>, take
  this idea through spec-factory, or build this spec end to end. Not for
  reviewing a diff or PR with no spec (use /spec-review), pushing or opening
  a PR outward (use /spec-ship), or tagging and cutting a release (use
  /spec-release).
metadata:
  owner: platform-core
  version: "0.1.0"
---

# spec-factory

One skill, five doc-state stations, one loop — from raw idea to one
verified local commit. `contracts/run.md` is the canonical contract and
arbitrates every rule; this file is the thin control panel.

## The line

```text
discover ──▶ spec ──▶ build ──▶ review ──▶ validate ──▶ done
               ▲         │          │           │
               └─────────┴──────────┴───────────┘  rework
```

## Stations

<!-- BEGIN generated: station-table (scripts/contract.py --render station-table) -->
| Station | State | Condition (all read from disk) |
|---|---|---|
| `discover` | done | intent.md exists, is filled (no template placeholder survives), holds 0 `NEEDS CLARIFICATION` markers, and carries `**Baseline**:` |
|  | otherwise | `AWAITING HUMAN (grill)` — the reason names the first failing criterion |
| `spec` | done | spec.md `Status` is `approved` or `done`, and `contract.lock.json` exists and its fingerprint equals the current one |
|  | READY | discover is done, and spec.md is missing, off-vocabulary, or `draft` with `check.py --contract-only` failing (the writer repairs); or `approved` with no lock yet (the session runs `lock`) |
|  | blocked | approved, but the lock's fingerprint differs — `contract drift since approval` |
|  | AWAITING HUMAN | `Status: draft` and `check.py --contract-only` exits 0 — `(confirm spec)` |
| `build` | done | every task is settled |
|  | READY | spec is done and `wave plan` admits at least one task |
|  | AWAITING HUMAN | a task carries `(blocked)`, or `(in-progress)` with nothing admitted — the reason names the task |
| `review` | done | build is done, a round is recorded, and the latest round's verdict is `clean` |
|  | READY | build is done and no round is recorded — the first round |
|  | READY | the latest round's verdict is `incomplete` — the reason names the reviewers still to record |
|  | READY | the latest round's verdict is `rework` and the round was not yet sent back — the reason names `review rework --attempt N` |
|  | READY | a round was sent back and built, or a validator `REWORK` opened one — the next round |
|  | AWAITING HUMAN | the latest round's verdict is `stuck` or `exhausted` — `(review <verdict>)` |
| `validate` | READY | review is done and no verdict is recorded; or `APPROVE` awaits `gate run`; or `REWORK` has a round inside the cap — the reason names the rework |
|  | blocked | the gates are red |
|  | AWAITING HUMAN | `APPROVE` with the gates green — `(commit)`; `ESCALATE_HUMAN` — `(validator escalated: <reasons>)`; `REWORK` past the cap — `(exhausted)`; or a gate row is SKIPPED and unruled — `(gate <name> skipped)` |
|  | done | the status holder records `**Delivered**: commit @ <sha>` |
<!-- END generated: station-table -->

## The station loop

Resolve `<skill_dir>` once per session with `scripts/skill-dir.sh`, then
repeat until `done` or a human stop:

1. Run `scripts/factory.py next <spec>` to find the first station that is
   not `done`. Never work a station while an earlier one waits.
2. Open that station's playbook under `stations/` (`stations/discover.md`,
   `stations/spec.md`, `stations/build.md`, `stations/review.md`, or
   `stations/validate.md`).
3. If `next` reports `AWAITING HUMAN` or `blocked`, stop and present the
   human gate or escalation — never auto-satisfy it.
4. For every agent spawn, emit inputs with `scripts/factory.py payload
   <spec> --role <role> [--task T###] [--attempt N]`, apply
   `references/model-assignment.md`, and spawn fresh.
5. Validate and record every digest through the station's engine verb
   (`wave done`, `review record`, `validate record`, or
   `scripts/digest_schema.py validate`). A write-capable role writes its
   digest to the `- Digest file:` path its payload names under
   `runs/digests/`; a read-only role's reply is saved by the session
   verbatim to a file of its own outside `runs/` and handed to the
   recording verb.
6. Re-run `scripts/factory.py next <spec>`.

## Human gates

Never auto-satisfied by any script or session:

- **discover** — every grill round; an unanswered round is a hard stop.
- **spec** — contract confirm: on the user's explicit yes, set
  `**Status**: approved` in `spec.md`, then run `scripts/factory.py lock <spec>`.
- **commit** — validate delivery summary (gate table, findings and
  resolutions, deviations, files changed, anything irreversible); only on
  the user's explicit yes tick `[x]`, set `**Status**: done`, make the one
  local commit, and write `**Delivered**: commit @ <sha>` in the status holder.
- **escalations** — a `(blocked)` task, stranded `(in-progress)`,
  `review stuck`, `review exhausted`, `ESCALATE_HUMAN`, contract drift, or
  an unruled `SKIPPED` gate row: stop until the user rules.

## Non-negotiables

- **Doc state is the only state** — every decision derives from
  `specs/<name>/` on disk, never from memory or transcripts. Reruns resume
  from files alone.
- **Strict write split** — only `scripts/factory.py` writes task markers,
  `runs/`, and `contract.lock.json` (a write-capable role's own digest
  file excepted); only the session writes `[x]`, `**Status**`, and
  `**Delivered**`; `notes/T###.md` is append-only for the builder (its
  own task id) and the session.
- **Agents never commit or push** — build ends at the verified local
  commit made by the session after the commit gate. Outward push/PR belongs
  to `/spec-ship`; tagging/release to `/spec-release`; ad-hoc diff review
  with no spec to `/spec-review`.
- **Validate every digest before reading** — malformed digests (exit 1) or
  missing required tools (exit 3) are fix-and-run-again refusals, never fix
  rounds and never status changes.

## Pointers

| Surface | Files |
|---|---|
| Canonical contract | `contracts/run.md` |
| Station playbooks | `stations/discover.md`, `stations/spec.md`, `stations/build.md`, `stations/review.md`, `stations/validate.md` |
| Agent protocol & rubrics | `protocol/shared-protocol.md`, `protocol/rubrics/code.md`, `protocol/rubrics/security.md`, `protocol/rubrics/ux.md`, `protocol/rubrics/ui.md` |
| Templates | `templates/intent.md`, `templates/spec.md`, `templates/spec-tiny.md`, `templates/tech.md`, `templates/tasks.md`, `templates/tests.md`, `templates/ux.md` |
| References | `references/model-assignment.md`, `references/sizing.md` |
| Engine & validators | `scripts/factory.py`, `scripts/check.py`, `scripts/digest_schema.py`, `scripts/contract.py`, `scripts/skill-dir.sh` |
