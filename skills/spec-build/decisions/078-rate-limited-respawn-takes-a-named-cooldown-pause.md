# D-078: a rate-limited retry or re-spawn takes a named cooldown pause (amends D-049)

**Context**. D-049 established that a spawn that did not answer is not a
failed implementation and bound retries at three, but named no pause
interval. A rate-limited provider was re-hit immediately, and each
immediate re-hit spent one of the three tries instead of letting the
limit clear.

**Decision** (amends D-049 decision 4's orchestrator mirror and extends
the kit-wide "Wait, then retry" rule):

1. **Canonical rule (`rules/engineering-rules.md` § Refusals and failed
   calls).** The **Wait, then retry** bullet names a **cooldown pause**
   before retrying a rate-limited call: the interval the error names,
   otherwise one minute before the second try and five minutes before
   the third; print `cooldown: <duration>` in run output, never a bare
   re-spawn.
2. **Carriers and hand-carried briefs.** `tools/kit-rules.py` injects
   the updated rule into `skills/spec-build/agents/developer.md` and
   `skills/spec-review/agents/spec-review-fixer.md`. The two review
   judge briefs that carry `## Refusals and failed calls` by hand
   (`skills/spec-review/agents/spec-review-confirmer.md` and
   `skills/spec-review/agents/spec-review-verifier.md`) carry the same
   cooldown pause wording. Root `agents/` personas are regenerated via
   `tools/agent-defs.py --target agy`.
3. **Orchestrator's mirror and glossary.** `skills/spec-build/SKILL.md`
   mirrors the cooldown pause in the "A spawn that did not answer is not
   a failed implementation" rule, citing `rules/engineering-rules.md`
   and `cooldown: <duration>`. `GLOSSARY.md` adds the `cooldown pause`
   term.
4. **No engine counter and no `rules/agent-limits.md` entry.** As in
   D-049 decision 3, the retry bound stays three and stays unenforced;
   `rules/agent-limits.md` holds engine-enforced budgets alone.

**Consequences**. A rate limit costs minutes rather than burning the
three retries in seconds, and the `cooldown: <duration>` line makes
each pause visible in run output. The cost if wrong: a provider whose
retry-after exceeds five minutes would be hit too early if the fallback
interval were used — the error's named interval wins by the wording.
Pinned by `tools/tests/test_kit_rules.py` and `tools/drift-check.py`.
