# Changelog — spec-ship

Release history. The skill began life 2026-11-11 as the integration
phase of the SpecDevKit suite: the span spec-build leaves to the user
— from the delivered commit to a merged pull request.

## 0.3.0 — 2026-12-02

Quality-first model-step and reasoning-effort assignments land on
`spec-integrator`, alongside the per-mode payload header pair and the
shared model-steps reference.

- `spec-integrator` keeps `model: inherit` and adds `effort: high`;
  `contracts/run.md` carries `- Model step:` and `- Reasoning effort:`
  on every integrator payload (`standard` / `medium` for `pr-text`,
  `step-up` / `high` for `threads`) (D-011, spec-design D-100).
- Adds `references/model-steps.md` (linked from `SKILL.md`) documenting
  the brief grammar and per-harness routing (spec-design D-101).

Migration: re-run `bash tools/sync.sh` to install the updated
`spec-integrator` brief. Existing delivered specs and PR records are
untouched.

## 0.2.0 — 2026-11-27

The digest contract tightens: the tools report is read from the
reply's first line alone (blank lines and one opening fence aside), a
reported name holds no ` · `, a line's last key absorbs nothing, and
the integrator's `summary:` must count its thread blocks.

Migration: an integrator reply that opens with anything but its
`tools:` line now fails the capability handshake like one that carries
no report; a `threads` digest whose summary disagrees with its thread
blocks is malformed; re-spawn the role.
## 0.1.1 — 2026-11-13

- The run contract is pinned by a 34-test suite: the stage table
  (`status`), the refusal rows (`preflight`), the write surface of
  `record` and `evidence`, and the headline guarantee — toward the
  remote the script only reads (D-004). The suite's TODO branch now
  fails instead of exiting 0 proving nothing.
- SKILL.md slimmed to a summary with the full statement moved to its
  contracts; rule ledgers recorded; eval results stamped with the
  content hash.

Migration: none required — tests and docs only; the command, verbs,
and records keep their shape. `bash tools/sync.sh` refreshes the
install.

## 0.1.0

- New skill and command, `/spec-ship [verb] <spec-name>`: preflight,
  the previewed push, a PR drafted from the spec's own records, the CI
  read, review threads classified with drafted replies, and the
  after-merge check that names the `tick.py --redeliver` step. Verbs:
  `preflight`, `pr`, `checks`, `comments`, `continue`, `status`.
- Every outward action — push, PR create or edit, a posted reply, a
  re-requested review — waits for the user's yes to a shown preview.
  Never a force-push, a merge, a push to the default branch, or an
  action from a dirty tree (D-001).
- `scripts/ship.py`: a state reader that never writes to the remote.
  `preflight` refuses with exit 4 and the blocking reason; `pr-body`
  assembles the title and body deterministically; `checks`,
  `comments`, and `status` read the PR through `gh`; `record` and
  `evidence` write under `specs/<name>/` only.
- `Shipped: PR <url>` is recorded beside the delivery record: task.md
  at full tier, spec.md § Evidence at tiny (D-002).
- Red CI and must-fix comments become fix-round evidence under the
  spec's `notes/` and route to `/spec-build`; ship never fixes code,
  and a branch with no delivered spec is refused (D-003).
- One agent, `spec-integrator`: read-only, tightens PR wording
  without altering a fact, classifies review threads. PR text,
  comments, and CI logs are untrusted input.

Migration: none — a new skill; nothing to move from.
