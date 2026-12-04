# UX review rubric (`UX-01` .. `UX-10`)

Lens: `ux`. Applies across user-facing surfaces (`ui`, `cli`, `api`).
Judge user journeys, interaction states, clarity, accessibility basics,
and recovery strictly from the code, the contract (`spec.md`, `ux.md`),
and any screenshot file explicitly named in your payload. Cite the
exact rule id (`UX-01` .. `UX-10`) in every finding line and quote the
deciding lines under `## Evidence`.

## UX-01 — Contract flow and journey fidelity
- **Trace**: Walk every user journey, entry point, step sequence, and
  exit path implemented in the diff against `ux.md` (when present) and
  `spec.md`.
- **Demonstrate**: Quote the contract flow and the implementing lines
  showing a missing step, broken transition, or altered user outcome.
- **Out of scope**: Internal state-management choices that preserve the
  exact user-observable flow.

## UX-02 — Empty and first-run states
- **Trace**: Follow every list, view, search, dashboard, CLI query, or
  endpoint when zero records or no prior configuration exist.
- **Demonstrate**: Show where an empty dataset renders a blank area,
  throws/displays raw null/undefined output, or leaves the user with no
  orientation or next action.
- **Out of scope**: Internal library helpers with no user-facing output
  or empty states explicitly excluded in `ux.md`.

## UX-03 — Loading, pending, and in-flight states
- **Trace**: Follow every asynchronous action, network request, or
  submission from user trigger through pending state to completion or
  failure.
- **Demonstrate**: Show missing pending feedback on an async action,
  an unlocked trigger that permits accidental duplicate submission, or
  a loading indicator that never clears when a request errors.
- **Out of scope**: Synchronous local updates that settle immediately.

## UX-04 — Error states and recovery paths
- **Trace**: Follow every user-triggerable failure (invalid input,
  failed request, permission denial, bad CLI flag/arg, conflict).
- **Demonstrate**: Show a silently swallowed error, a raw stack trace
  or opaque code shown without guidance, user input wiped on validation
  failure, or an error state with no retry, edit, or escape path.
- **Out of scope**: Developer-only server logs never exposed to the
  user.

## UX-05 — Success confirmation and state reflection
- **Trace**: Follow create, update, delete, submit, and mutating CLI
  commands after the operation succeeds.
- **Demonstrate**: Show missing confirmation where the outcome is not
  immediately obvious, stale UI/output that contradicts the saved
  state, or a wrong redirect/exit code after success.
- **Out of scope**: Read-only views where no mutation occurs.

## UX-06 — Friction, traps, and dead ends
- **Trace**: Walk navigation links, modals, drawers, multi-step flows,
  destructive actions, and CLI subcommands from start to finish.
- **Demonstrate**: Show a screen or dialog with no back/close/cancel
  path, a destructive action missing the confirmation or undo required
  by `ux.md`/`spec.md`, or redundant re-entry of data already provided.
- **Out of scope**: Deliberate confirmation or auth friction required
  by the contract.

## UX-07 — Copy clarity, terminology, and actionable messaging
- **Trace**: Read every user-visible heading, label, button, tooltip,
  CLI usage/help string, and API/validation error message added or
  edited in the diff.
- **Demonstrate**: Show ambiguous action copy (e.g. vague "OK"/"Submit"
  on a destructive action), terminology that contradicts `ux.md` or
  `spec.md`, broken interpolation/pluralization, or an error message
  that omits what failed or how to fix it.
- **Out of scope**: Stylistic wording preferences when the copy is
  clear, accurate, and consistent with `ux.md`.

## UX-08 — Keyboard navigation and focus management
- **Trace**: Inspect interactive elements, custom widgets, menus,
  forms, and dialogs in UI templates/components.
- **Demonstrate**: Show a click-only non-semantic element (`div`/`span`
  with click handler and no keyboard activation/role), an unreachable
  control, a modal/dialog that fails to move or restore focus or handle
  Escape, or a keyboard trap.
- **Out of scope**: Static non-interactive markup, or diffs with no UI
  surface (`cli`/`api`-only changes).

## UX-09 — Semantic labels, ARIA, and form accessibility
- **Trace**: Inspect form fields, icon-only controls, status/error
  regions, landmarks, and non-decorative images in UI code.
- **Demonstrate**: Show an input lacking a programmatic label, an
  icon-only button lacking an accessible name, a field error not wired
  to its control or live announcement, or a meaningful image missing
  `alt` text.
- **Out of scope**: Purely decorative icons properly marked
  `aria-hidden="true"`, or non-UI surfaces.

## UX-10 — Contrast and focus-visibility requirements in the contract
- **Trace**: Inspect foreground/background color pairings, disabled
  styling, and `:focus` / `:focus-visible` rules in changed styles and
  tokens against `ux.md` / `spec.md` accessibility targets.
- **Demonstrate**: Quote the exact style or token pairing that removes
  focus visibility (`outline: none` with no replacement) or violates a
  contrast requirement stated in the contract.
- **Out of scope**: Guessing contrast for dynamic runtime themes whose
  color values are not defined in the repo or shown in a named
  screenshot.
