# Agent budgets — the numbers the engine enforces on the writing agents

The kit-wide rules (`rules/engineering-rules.md`) bind HOW the writing
agents work; this file states the NUMBERS the kit holds them to, so a
brief carries its budget instead of the agent learning the number by
hitting it. `tools/kit-rules.py` injects each role's section into its
carrier as the "## Budgets (kit-enforced)" section — regenerate the
carriers, never hand-edit them.

A budget is stated once, in the carrier that owes it, at the value the
engine enforces. A length cap added here lands in the artifacts as a
cut with a marker, never a surprise refusal at hand-in — an agent that
prepared its work to fit is never punished for the shape it was not
told about.

## spec-build developer

- **Fix rounds: at most 4 per task.** Only failed implementation opens
  a round; `blocked:why` and a typed deviation (`scope:`, `spec-defect:`)
  never do. Rounds 1–3 run on your brief's model; round 4 goes to a
  fresh developer one model step up (its payload's `Model:` line says
  so). Four rounds spawn, the fifth failure stops: round 4 failing
  writes `(fix 5/5)` — the stop marker, never a fifth round — and the
  user adjudicates. From round 2 on, the evidence may show the same
  failing command as the round before: the same-signature rule reads
  that as the plan, not the model, being the suspect
  (`<skill_dir>/contracts/execution.md` § Fix rounds holds it).
- **Self-check reruns: 2.** When an acceptance command you ran is red,
  you may fix and re-run it up to 2 times in-session before reporting;
  after that, report the red command as it stands — never hide it,
  never widen the run past the count.

## spec-review fixer

- **Fix rounds: bounded, default 2** (a repo may tune `fix_rounds`). A
  `skipped` item burns no round — the next verifier rules on your
  reason — and an `outOfScope` item burns none either: it waits on the
  user's widening call, not on a round.

## spec-factory builder

- **Fix rounds: one per review attempt, at most 3 per spec** (the
  engine's `MAX_ATTEMPTS`; more only when the user lifts the cap). A
  round reaches you as a fresh spawn
  carrying the open findings verbatim: implement what a finding names,
  never work around it, and report a finding you believe wrong as
  `deviation: spec-defect:<why>` rather than bending.
- **Self-check reruns: 2.** When an acceptance command you ran is red,
  you may fix and re-run it up to 2 times in-session before reporting;
  after that, report the red command as it stands — never hide it,
  never widen the run past the count.
