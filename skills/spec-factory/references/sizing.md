# Sizing a spec — tier, risk, UX, surfaces, and checks

The headers in `specs/<name>/spec.md` right-size the contract artifacts and
configure the review panel and mechanical gates. They never weaken the
gates: approval lock (`contract.lock.json`), review loop, validator, and
commit gate run identically at every tier and risk level.

## Choosing `**Tier**`

- **`Tier: tiny`** (`templates/spec-tiny.md`) — a small, single-area,
  low-risk change where one file can honestly hold the entire contract.
  - Files in `specs/<name>/`: `intent.md`, `spec.md` (with `## Tasks`
    required and `## Tests` optional), and optional `ux.md`. There is no
    `tech.md`, `tasks.md`, or `tests.md`.
  - `spec.md` itself is the **status holder** (holds task markers and the
    `**Delivered**:` record).
  - Use for isolated bugfixes, hotfixes, small CLI flags, single-module
    tweaks, or self-contained refactors with clear blast radius.
- **`Tier: full`** (`templates/spec.md`, `templates/tech.md`,
  `templates/tasks.md`, `templates/tests.md`, optional `templates/ux.md`) —
  any change that spans multiple modules, introduces new architecture or
  storage/schema state, alters security/auth boundaries, needs grounded
  `§ Code state` before touching code, or warrants a separate blind
  black-box test contract.
  - `tasks.md` is the **status holder**.
  - When unsure between `tiny` and `full`, choose `full` if multiple files
    interact non-trivially or if reviewers need an explicit design contract
    to judge drift.

## Choosing `**Risk**`

`**Risk**` takes `low | medium | high` (absent reads `medium`):

- **`low`** — localized, easily reversible change with no security,
  persistence, migration, or cross-cutting impact.
- **`medium`** — standard feature, bugfix, or refactor touching real user
  or service behavior.
- **`high`** — auth, secrets, cryptography, permission boundaries,
  migrations, irreversible data changes, payment/billing paths, or wide
  cross-cutting changes. Setting `**Risk**: high` forces **all four
  reviewers** (`code`, `security`, `ux`, `ui`) to run on every review
  attempt with reason `risk: high`.

## Choosing `**Type**`

Inherited from `intent.md`: `feature | bugfix | hotfix | refactor |
upgrade`. A `hotfix` is a small urgent bugfix typically paired with
`Tier: tiny`; a `bugfix` should include a failing-before-fix proof; a
`refactor` or `upgrade` should prove existing behavior is preserved.

## When `ux.md` is warranted

`ux.md` (`templates/ux.md`) is optional at both tiers. Include it whenever
the change creates or modifies:

- user-visible screens, pages, dialogs, forms, or visual components;
- multi-step interactive flows (web, desktop, mobile, or interactive CLI);
- non-trivial UI states (empty, loading, populated, error, disabled,
  unauthorized);
- accessibility-sensitive controls (keyboard focus, semantics, contrast) or
  user-facing error and confirmation copy.

Skip `ux.md` for pure backend logic, libraries, internal tooling, or
non-interactive batch/API work where no screen or flow design is needed. As
a rule of thumb, whenever `ui` appears in `**Surfaces**`, write `ux.md`.

## What `**Surfaces**` should say

`**Surfaces**` is optional and accepts only a comma-separated subset of
these eight tokens (`contracts/run.md` § Headers):

`ui`, `cli`, `api`, `auth`, `data`, `deps`, `secrets`, `crypto`

Omit the `**Surfaces**:` line entirely if none apply, or write `none`,
which names no surface — never an off-vocabulary word like `backend`
(an off-vocabulary token fails `scripts/check.py`).

Surfaces drive automatic reviewer selection alongside diff path patterns:

| Surface tokens | Reviewers selected (in addition to `code`, which always runs) |
|---|---|
| `auth`, `api`, `data`, `deps`, `secrets`, `crypto` | `security` |
| `ui`, `cli`, `api` | `ux` |
| `ui` | `ui` |

Choose every surface the contract genuinely touches even if the initial
task list looks small; omitting a surface does not hide a matching path
(the diff path patterns in `scripts/contract.py` still trigger reviewers),
but declaring surfaces makes intent explicit at `spec` review time.

## What `**Checks**` should say

`**Checks**` names the repository's own verification command run from the
repo root by `scripts/factory.py gate run` (the `checks` gate):

- **Preferred**: a concrete, backticked command that runs the repo's
  existing test/lint/typecheck suite — for example `` `pytest` ``,
  `` `npm test` ``, `` `cargo test` ``, or `` `make test` ``. Confirm the
  command actually works in the repo before locking the spec.
- **When no repo check exists**: write `` `none — <why>` `` (for example,
  `` `none — documentation-only repository with no test runner` ``). Never
  invent a no-op command like `true` to force a green pass: `none — <why>`
  honestly marks the `checks` gate `SKIPPED`, which stops `validate` at
  `AWAITING HUMAN (gate checks skipped)` until the user explicitly rules it
  with `scripts/factory.py gate rule`.
