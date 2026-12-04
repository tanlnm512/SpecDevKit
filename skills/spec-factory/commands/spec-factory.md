---
description: Run a change from idea to one verified local commit through five doc-state stations (discover, spec, build, review, validate); human-gated at grill, spec confirm, escalations, and commit
argument-hint: "[discover|spec|build|review|validate|status|next] [spec-name]"
skills: spec-factory
---

Run the spec-factory skill (auto-mounted) for this request: $ARGUMENTS

Verb routing. `$1` is read as a verb whenever it is one of `discover`,
`spec`, `build`, `review`, `validate`, `status`, `next` — verbs always win.
Any other `$1` is treated as a spec name for the default full run. With no
arguments, ask for a kebab-case spec name (or inspect `specs/` to confirm
which existing spec to resume).

- *(no verb / a spec name)* → the default full run: run
  `scripts/factory.py next <spec>`, open the active station's playbook
  under `stations/`, run it until it finishes or stops at a human gate,
  and advance station by station until `validate` finishes at the commit
  gate. Safe to re-run at any point — resumes strictly from doc state under
  `specs/<name>/`.
- `discover <spec>` → open `stations/discover.md`: probe the repo for facts
  first, run batched frontier grill rounds (hard stop on any unanswered
  round), close all open questions, and verify `specs/<name>/intent.md`
  with `scripts/check.py <spec> --intent-only`.
- `spec <spec>` → open `stations/spec.md`: size the contract (`tiny` or
  `full`), spawn `factory-spec-writer` and blind `factory-test-writer`,
  verify with `scripts/check.py <spec> --contract-only`, stop at
  `AWAITING HUMAN (confirm spec)`, and only on explicit user yes set
  `**Status**: approved` and run `scripts/factory.py lock <spec>`.
- `build <spec>` → open `stations/build.md`: run `scripts/factory.py next
  <spec>` first (refuses to advance if `discover` or `spec` is not `done`),
  then run non-overlapping waves (`wave plan`, `wave claim`, fresh
  `factory-builder` spawns, `wave done`) until all tasks land or a task
  parks at `AWAITING HUMAN`.
- `review <spec>` → open `stations/review.md`: verify `build` is `done`,
  run `review diff`, `review plan`, one fresh wave of selected reviewers,
  `review record`, and `review verdict` — advancing to `validate` on
  `clean`, opening `(fix n/3)` back to `build` on `rework`, or stopping at
  `AWAITING HUMAN` on `stuck` or `exhausted`.
- `validate <spec>` → open `stations/validate.md`: verify `review` is
  `done`, read every embedded check and proof command before running
  `gate run`, settle any `SKIPPED` gate rulings, spawn `factory-validator`
  and run `validate record`, and on `APPROVE` with green gates stop at
  `AWAITING HUMAN (commit)` — ticking `[x]`, setting `**Status**: done`,
  making the one local commit, and recording `**Delivered**: commit @ <sha>`
  only on the user's explicit yes.
- `status <spec>` → read-only status report: run `scripts/factory.py state
  <spec>` and `scripts/factory.py ledger verify <spec>` and display all
  five stations without modifying any file.
- `next <spec>` → read-only next-step probe: run `scripts/factory.py next
  <spec>` and report the single station the line stands at and its reason.
- out-of-scope asks → never handled here: reviewing a diff or PR with no
  spec routes to `/spec-review`; pushing a branch or opening a PR outward
  routes to `/spec-ship`; tagging or cutting a release routes to
  `/spec-release`.
