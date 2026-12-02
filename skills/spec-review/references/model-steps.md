# Model steps and reasoning effort

Every kit role declares a relative **model step** and a **reasoning
effort** in its brief frontmatter, and every spawned payload carries
both as a harness-neutral header pair. Harnesses differ in how they
express model selection and thinking effort; this reference states the
grammar, the payload pair, and how each harness applies them.

## Brief frontmatter grammar

Every brief under `skills/*/agents/*.md` uses three independent keys:

- `model: inherit | sonnet` — exact, case-sensitive allow-list.
  `inherit` means the session model (`standard`); `sonnet` means one
  step cheaper (`economy`). Hardcoded provider model IDs are never used.
- `model-step: step-up` — optional independent key, valid only beside
  `model: inherit` (pairing `model-step: step-up` with `model: sonnet`
  is refused). Means one model step above the brief's own model, never
  a hardcoded model ID.
- `effort: low | medium | high` — reasoning effort, declared on every
  brief. Independent of the agent-count `**Effort**` tier.

Unknown tokens in any of the three keys are refused by the def
generators before any file is written.

## Payload header pair

Every spawned payload — from `graph.py`, `review_orchestrator.py`, or a
skill's run contract — carries two harness-neutral header lines:

```text
- Model step: <economy|standard|step-up>
- Reasoning effort: <low|medium|high>
```

Default values come from the role's brief frontmatter. Per-node,
per-ask, and per-mode exceptions override those defaults on the payload
header itself (for example, `spec-analyst` is `standard` / `high` in
its brief, while its `intent` and `constitution` payloads carry
`standard` / `medium`). Read the payload pair on every spawn and map it
to the harness's spawn controls.

## Per-harness handling

| Harness | Generated / installed def | How the session applies the payload pair |
|---|---|---|
| **Factory Droid** | `model: inherit` on every def (a guessed Factory model ID is a load error); `model-step:` and `effort:` omitted | Model step and reasoning effort ride the Task call's `complexity` argument. Pass `complexity` explicitly on every Task call — never omit it:<br>- `Model step: step-up` → `complexity: heavy`<br>- Otherwise, `Reasoning effort: high` or `medium` → `complexity: medium`; `low` → `complexity: light`<br>Use `explorer` with an explicit `complexity` tier for read-only roles (and `worker` with an explicit `complexity` tier for write-capable roles). Never configure `medium` as a GLM reasoning effort value in Droid's `subagentModelSettings` (use `low`, `high`, or `max`). |
| **omp** | `model: "@smol"` for `economy` (`model: sonnet`), no `model` line for `standard` (`model: inherit`), `model: "@slow"` (quoted) for `step-up` (`model-step: step-up`); `thinking-level: <low\|medium\|high>` matching `effort:` | The def aliases carry the brief's defaults; `@slow` is omp's comprehensive role alias, not a guaranteed one-step-up above every session model. When a payload overrides the brief's step or effort, pass the override on the spawn call if supported, or spawn a general-purpose agent on the stronger model. |
| **Claude Code** | Briefs are byte-copied to `~/.claude/agents/`; `model:` and `effort:` are honoured, `model-step:` is inert (ignored) | For `step-up` (from `model-step: step-up` or a payload override), pass the stronger model alias at spawn time with the payload's `effort` — or, if the spawn call cannot override a registered type's model, spawn a general-purpose agent on the stronger model with the full brief. |
| **Byte-copy / Antigravity (agy)** | Root `agents/*.md` personas are byte-verbatim copies of the briefs; `model-step:` and `effort:` carry verbatim and are inert | Apply the payload pair at spawn time if the harness supports model/effort overrides; otherwise spawn a general-purpose agent on the stronger model for `step-up`. |
| **OpenCode, Kilo, ZCode, Codex, Gemini CLI** | Not expressible in a def: OpenCode and Kilo omit `model:`, `model-step:`, and `effort:` (Kilo never forwards unknown keys to the provider); ZCode, Codex, and Gemini CLI ship no kit agent defs | The session honours the payload pair through its own spawn-time model and effort pick, or by spawning a general-purpose agent on the stronger model for `step-up`. |

## Inline sessions

When a role runs inline in the orchestrator session — on a harness
without subagent dispatch, or in `spec-review`'s fast mode — a
`step-up` role requires a step-up session. If the session itself is not
running on a stronger model, the inline role runs on whatever model the
session holds.

## Fix-round rule

In `spec-build` execute fix rounds, rounds 2 and 3 keep round 1's model
step (`standard` / `high`). Round 4 steps up to `step-up` / `high` and
carries the `- Model:` step-up sentence alongside the payload pair.
