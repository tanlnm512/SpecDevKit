# D-015: the stage-2a researcher is an archetype with a brief

Stage 2a named "a neutral researcher subagent" (`SKILL.md`,
`contracts/run.md`) with no brief, registered agent type, `model:` line,
or `effort:` line — the session improvised the prompt on every run. It
was the skill's one spawned role with no brief, leaving its model step,
reasoning effort, and tool boundaries outside the kit's brief grammar
(spec-design D-097, D-100) and def generators (`tools/omp-defs.py`,
`tools/agent-defs.py`).

**Decision**:

1. **Ship `skills/spec-discover/agents/researcher.md` (`name: spec-researcher`)**
   with `model: inherit`, `effort: medium`,
   `tools: Read, Grep, Glob, WebSearch, WebFetch`, and `disallowedTools`
   blocking writes (`Write`, `Edit`, `NotebookEdit`) and spawns
   (`Agent`, `Task`, `SendMessage`). It returns the stage-2a evidence
   pack in the pinned format (at most 8 lines,
   `<finding> — <url> (accessed <YYYY-MM-DD>)`, or the pinned
   internal-idea / failed-gather notice) and nothing else.
2. **Name the archetype in `SKILL.md` and `contracts/run.md`** —
   `spec-researcher` where registered, otherwise a generic spawn leading
   with the `agents/researcher.md` body (frontmatter stripped,
   byte-verbatim), opening with `- Model step: standard` and
   `- Reasoning effort: medium` (matching `agents/researcher.md`); the
   session itself gathers inline where it cannot spawn. Panel
   independence (D-002) is untouched: the researcher is never a lens
   seat, and no tools report or digest schema is added for it.
3. **Regenerate the root `agents/researcher.md` persona** via
   `tools/agent-defs.py --target agy` and list `discover: panelist,
   researcher` in `AGENTS.md`.

**Consequences**: every target dialect (`omp-defs.py`, `agent-defs.py`
for opencode/droid/kilo/agy) generates a `researcher.md` def
automatically from the brief's frontmatter, and `grade.py` and
`tools/brief_grammar.py` cover it alongside the rest of the kit. The
cost if wrong: a harness that cannot spawn or drops a web tool
(`omp-defs.py` maps `WebSearch -> web_search` and drops `WebFetch`)
either gathers with the tools it has or fails the spawn, in which case
the session falls back to gathering inline per `contracts/run.md`.
Pinned by `skills/spec-discover/tests/test_flow_contracts.py`
`PanelContractTests::test_researcher_brief_is_def_generator_compatible`
and `tools/tests/test_brief_grammar.py`, `test_omp_defs.py`,
`test_agent_defs.py`.
