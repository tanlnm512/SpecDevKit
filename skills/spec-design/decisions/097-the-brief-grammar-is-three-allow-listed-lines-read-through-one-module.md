# D-097: the brief grammar — `model`, `model-step` and `effort` are three allow-listed lines, read through one module

D-012 and D-016 moved the model step into the briefs and let
`tools/omp-defs.py` derive omp's side from each brief's own `model:`
line. The derivation was a catch-all: any value other than exactly
`inherit` rendered `model: "@smol"`. That read the one value the
briefs carried and guessed at every other — `opus`, a provider id or a
misspelled `Inherit` became a step down on omp, with no error — while
the same line reached the two byte-copy targets (Claude Code's agents
root, the committed agy personas) verbatim, where nothing checked it.
`effort:` was honoured only as exactly `low` and dropped otherwise. And
a brief could not say what D-068 and D-087 already said in a payload —
one model step above the brief's own model: the candidates were a
`model:` value (`inherit+1`, `step-up`), which lands on Claude Code and
agy as a value in a field they read, and `inherit+1` collides with the
engine's own `{model}` token.

**Decision** (canonical for the kit; extends D-012 and D-016, amends
neither):

1. **Three lines, exact lists.** A brief states its model step and its
   reasoning effort in frontmatter, nowhere else: `model:` takes
   `inherit` or `sonnet`; `model-step:` takes `step-up`; `effort:`
   takes `low`, `medium` or `high`. The lists are exact and
   case-sensitive — `Sonnet`, `"sonnet"`, `xhigh` and `inherit+1` are
   outside the grammar — and an empty value reads as no line. `effort`
   is reasoning effort, never the contract's `**Effort**` tier (D-070),
   which stays an agent count. No model id: a step is relative to the
   brief's own model, for the harness to resolve (D-068 decision 4).
2. **The step is read off the two model lines together.** `economy` is
   `model: sonnet`; `step-up` is `model-step: step-up`; anything else is
   `standard`. The marker is valid only beside `model: inherit` — a
   relative step on an absolute tier is ambiguous, so `sonnet` with
   `step-up` is refused — and a brief that names no model reads as
   `inherit`, as the engine already reads it (`specstate.brief_model`;
   D-087 decision 1), so the marker beside no `model:` line is the
   inherit pair.
3. **One module, three readers.** `tools/brief_grammar.py` holds the
   lists once and is imported by `tools/omp-defs.py`,
   `tools/agent-defs.py` and `tools/grade.py`. It offers
   `validate(fields, path)` — every offending value as a string naming
   the file and the token — and the readers `step_of(fields)` and
   `effort_of(fields)`. Skill scripts do not import it (skills ship
   alone): each reads frontmatter with a reader of its own.
4. **Both generators refuse before the first write.** Their `parse()`
   stays total — it runs when the test modules import — and learns the
   new key; the gate sits in each staging loop, which runs before the
   first destination write: an off-grammar value exits non-zero naming
   the file and the token. sync.sh renders omp in its preflight
   unconditionally, so one refused value stops the whole sync
   ("PREFLIGHT FAILED — nothing was written") ahead of the Claude and
   agy copies, which have no generator and so no gate of their own.
5. **Each dialect renders what it can say and omits the rest, never
   silently.**

   | Target | `inherit` | `sonnet` | `model-step: step-up` | `effort` |
   |---|---|---|---|---|
   | omp | no model line | `model: "@smol"` | `model: "@slow"`, quoted | `thinking-level: <same>` |
   | droid | `model: inherit` | `model: inherit` | omitted — one stdout notice, shared with `effort` | omitted — the same notice |
   | opencode | no model line | no model line | omitted — one stdout notice | omitted |
   | kilo | no model line | no model line | omitted — one stdout notice, never forwarded | omitted |
   | Claude Code, agy (byte copies) | carries | carries | carries | carries |

   `@slow` is omp's comprehensive role, not a guaranteed step up: per
   omp's docs and source (read 2026-12-02, not observed in a running
   omp), `modelRoles.slow` is the owner's config, and an alias the
   owner has not configured first inherits a configured `default` and
   then falls to omp's built-in chain, which ends at the first
   available model. Droid ignores `reasoningEffort` under `model:
   inherit`, so a droid def never carries it and the step rides the
   Task call's `complexity` (D-015, D-017). opencode expresses effort
   only as a variant of a provider-qualified model id, which the kit's
   briefs do not carry. Kilo's docs say a key it does not know is
   passed on to the provider, so its def is built from nothing but the
   lines the renderer writes.
6. **The grader reports; it does not gate.** `tools/grade.py` keeps
   `HARDCODED_MODEL` as it was and applies the allow-list beside it as
   an A3 penalty: 3 points per offending token, a provider-specific
   name counted once. `main` still exits 0 — the gate is the
   generators'.

**Consequences**: a brief is the one place a role's step and effort
are decided, and every dialect reads the same three lines or says that
it cannot. No shipped brief carries `model-step:` or `effort:` at this
decision; the assignment that puts them there is each skill's own
record. The costs if this is wrong: a brief outside the grammar stops
a sync until its line is fixed, where before it installed silently on
the wrong tier; `@slow` can resolve to the session's own model on an
install that configures neither `slow` nor `default`, so a step-up
role runs as standard there without an error; the byte-copy targets
carry the two new lines inert where a harness ignores a field it does
not know — documented for Claude Code, not verified for agy; and
`thinking-level` follows omp's own token list, of which the kit names
three. Pinned by `tools/tests/test_brief_grammar.py` (the lists, the
pair rule, the readers, and the agreement between the module's reader
and both generators' `parse()` on every shipped brief),
`test_omp_defs.py` `BriefGrammarRenderTests` and `GrammarGateTests`,
`test_agent_defs.py` `GrammarGateTests` and the grammar tests of its
`OpencodeDefsTests`, `DroidDefsTests`, `KiloDefsTests` and
`AgyDefsTests`, `test_grade.py` `GrammarPenaltyTests`, and
`test_sync.py`
`SyncShTests::test_an_off_grammar_brief_stops_the_sync_before_any_write`.
