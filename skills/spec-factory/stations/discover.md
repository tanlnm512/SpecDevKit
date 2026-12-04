# Station: discover

Turn a raw idea or change request into a grounded, unambiguous
`specs/<name>/intent.md` through repo probing and batched frontier
grilling. `contracts/run.md` arbitrates every state condition.

## Entry and done conditions

- **Enter when**: `scripts/factory.py next <spec>` prints
  `discover — AWAITING HUMAN (grill)`.
- **Done when**: `specs/<name>/intent.md` exists, is filled (no template
  placeholder survives), holds 0 `NEEDS CLARIFICATION` markers, and carries
  `**Baseline**:` (verified by `scripts/check.py <spec> --intent-only`).

## What the session does itself

1. Pick or confirm the kebab-case `<name>` for `specs/<name>/`.
2. **Probe the repo before asking** — finding facts is never the user's
   job. Read and grep the repo yourself for existing entry points,
   conventions, data structures, tests, and constraints, and capture
   `**Baseline**: <version @ sha>` from the current HEAD (or `none @ -`
   without git) plus `**Type**:` (`feature | bugfix | hotfix | refactor |
   upgrade`).
3. If `specs/<name>/intent.md` does not exist yet, scaffold it from
   `templates/intent.md`, capturing the user's Problem verbatim where
   possible, Audience, scout-verified Constraints, and initial FR seeds.
4. **Run the grill** until the design frontier is empty:
   - **Scan the draft for phrasing failures** before building the tree:
     - vague verbs ("improve X", "help with Y") → name the concrete
       operation, where it changes, and for whom;
     - missing acceptance criteria ("faster", "better", "clean") → name the
       observable outcome that proves done;
     - symptoms ("it's broken") → pin exact input, expected vs actual;
     - assumed prior knowledge or undefined references ("the usual way",
       "like competitor X") → fetch the fact or state the concrete property;
     - undefined audience or implicit output shape → pin who uses it and
       the exact format/structure;
     - missing boundaries ("do whatever it takes") → pin explicit Scope out;
     - silent quality bounds → triage security, privacy, performance,
       reliability, observability, and accessibility ("none, because …" is
       a valid answer);
     - privileged or bypass paths ("admin", "force", "override", "skip") →
       pin who may invoke it and how the system verifies authority from the
       caller;
     - unpinned counts, windows, limits, sizes, or timeouts → pin default,
       unit, indexing/counting rule, zero/off semantics, and bad-value
       behavior;
     - general rules ("all requests", "all users") → pin exemptions and
       their edge behavior.
     Facts behind any row stay the session's job; only genuine judgment
     calls go to the user.
   - **Map the design tree and find the frontier** — every open decision
     whose prerequisites are already settled belongs in this round;
     questions that depend on an unsettled answer wait for a later round.
   - **Write open markers before asking** — on the first round (and whenever
     new branches emerge), record every open frontier question under
     `## Questions` in `specs/<name>/intent.md` as
     `- [NEEDS CLARIFICATION: <question>]` before presenting the round.
   - **Ask one batched frontier round** — present the whole current
     frontier in one turn. Each question is numbered (`Q1`, `Q2`, …),
     titled, states why it matters, offers 2–3 viable options where useful,
     and carries a recommended answer worded so "yes" accepts it:

     ```text
     Q1 — <question title>: <why it matters and viable options>
     Recommended: <default answer the user can confirm with "yes">
     ---
     Q2 — <question title>: <why it matters and viable options>
     Recommended: <default answer>
     ```

     "Go with your recommendations" is a valid blanket answer: close the
     round at its recommended answers and record it as a blanket answer.
     Put the round through the harness's structured question tool where one
     exists (splitting across consecutive calls if capped — never truncating
     the frontier); otherwise print the formatted round directly.
   - **Partial answers** — questions left unanswered stay open
     `NEEDS CLARIFICATION` markers and are re-asked alone in the next round.
     Silence is never assent.
   - **Close each answered question** into `intent.md` in exactly one of
     three states:
     - **answered** — folded into Problem, Audience, Constraints, or FR
       seeds;
     - **deferred** — added to `## Scope out` with a one-line reason (only
       on the user's explicit assent);
     - **assumed** — added to `## Assumptions` with what would invalidate it
       (only on the user's explicit assent).
     Replace each resolved marker under `## Questions` with its closed
     bullet so downstream spec authoring inherits the reasoning.
   - **Split signal** — recompute the frontier after each round and end when
     it is empty. If the tree keeps sprouting new branches instead of
     converging around round 4, stop adding rounds and offer to split the
     work into separate specs.
5. Once zero `NEEDS CLARIFICATION` markers remain and no placeholders
   survive, run `scripts/check.py <spec> --intent-only` (must exit 0), then
   run `scripts/factory.py next <spec>` to confirm `discover` is `done`.

## What it spawns

Spawning is optional in `discover`. Spawn `factory-researcher` only when
substantial repo exploration, external documentation, or unfamiliar APIs
must be verified before framing a grill round.

- **Role**: `factory-researcher` (`agents/factory-researcher.md` —
  `economy` / `medium`, read-only: `Read, Grep, Glob, WebSearch, WebFetch`;
  writes nothing).
- **Payload**: emit items 1, 3, and 4 with
  `scripts/factory.py payload <spec> --role factory-researcher`, attach the
  brief body (frontmatter stripped) when the harness does not register the
  role, include the specific factual questions to answer, and apply
  `references/model-assignment.md`.
- **Digest check**: save the reply to a scratch file outside `runs/` and
  run `scripts/digest_schema.py validate researcher <file> --require-tools`
  before reading any finding into `intent.md`. Exit 1 (malformed) or exit 3
  (tools short) is a refusal: re-spawn fresh, never guess around it.

## Engine verbs (in order)

1. `scripts/factory.py next <spec>`
2. *(optional, when research is needed)*
   `scripts/factory.py payload <spec> --role factory-researcher`
3. *(optional, after researcher returns)*
   `scripts/digest_schema.py validate researcher <file> --require-tools`
4. `scripts/check.py <spec> --intent-only`
5. `scripts/factory.py next <spec>`

## What it records

- Session writes `specs/<name>/intent.md` — the sole contract artifact of
  this station.
- Neither the session nor `factory-researcher` writes `spec.md`, `runs/`, or
  `contract.lock.json` during `discover`.

## Human stop

Every grill round is a human gate. **Hard stop on non-answer**: if a round
returns unanswered, empty, skipped, or auto-answered without waiting for
the user, print the formatted round clearly and **end the turn**. Do not
adopt your recommended answers, do not remove `NEEDS CLARIFICATION` markers,
and do not advance to `spec`.

## Resume

Run `scripts/factory.py next <spec>` and
`scripts/check.py <spec> --intent-only`. Read `specs/<name>/intent.md`:
every remaining `NEEDS CLARIFICATION` marker is the live frontier. Continue
grilling only those open markers (never re-asking closed questions) until
`check.py --intent-only` exits 0.
