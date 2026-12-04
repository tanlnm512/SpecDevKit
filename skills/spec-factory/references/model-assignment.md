# Model assignment and reasoning effort

Every `spec-factory` role declares a relative **model step** and a
**reasoning effort** in its brief frontmatter, and every spawned payload
emitted by `scripts/factory.py payload` carries both as a harness-neutral
header pair. Harnesses express model selection and thinking effort
differently; this reference states the grammar, role defaults, the
factory's one runtime override, and how each harness applies the pair at
spawn time.

## Brief frontmatter grammar

Every brief under `agents/` uses three independent keys validated by
`tools/brief_grammar.py`:

- `model: inherit | sonnet` — exact, case-sensitive allow-list. `inherit`
  means the session model (`standard`); `sonnet` means one step cheaper
  (`economy`). Hardcoded provider model IDs are never used.
- `model-step: step-up` — optional independent key, valid only beside
  `model: inherit` (pairing `model-step: step-up` with `model: sonnet` is
  refused). Means one model step above the session model, never a hardcoded
  model ID.
- `effort: low | medium | high` — reasoning effort, declared on every brief.

Unknown tokens in any of the three keys are refused by the def generators
before any file is written.

## Role defaults

| Brief | Frontmatter | Default model step | Default effort |
|---|---|---|---|
| `agents/factory-researcher.md` | `model: sonnet`, `effort: medium` | `economy` | `medium` |
| `agents/factory-spec-writer.md` | `model: inherit`, `effort: high` | `standard` | `high` |
| `agents/factory-test-writer.md` | `model: inherit`, `effort: high` | `standard` | `high` |
| `agents/factory-builder.md` | `model: inherit`, `effort: high` | `standard` (last attempt: `step-up`) | `high` |
| `agents/factory-reviewer-code.md` | `model: inherit`, `model-step: step-up`, `effort: high` | `step-up` | `high` |
| `agents/factory-reviewer-security.md` | `model: inherit`, `model-step: step-up`, `effort: high` | `step-up` | `high` |
| `agents/factory-reviewer-ux.md` | `model: inherit`, `effort: high` | `standard` | `high` |
| `agents/factory-reviewer-ui.md` | `model: inherit`, `effort: high` | `standard` | `high` |
| `agents/factory-validator.md` | `model: inherit`, `model-step: step-up`, `effort: high` | `step-up` | `high` |

## Payload header pair

Every spawned payload from `scripts/factory.py payload <spec> --role <role>
[--task T###] [--attempt N]` opens with two harness-neutral header lines:

```text
- Model step: <economy|standard|step-up>
- Reasoning effort: <low|medium|high>
```

Read the payload pair on every spawn and map it to the harness's spawn
controls. Never ignore a payload override in favor of the static brief
default.

## Factory override: builder last-attempt step-up

`spec-factory` carries exactly one runtime override over brief defaults:

- On initial implementation and fix rounds 1 and 2, `factory-builder` runs
  at its brief default (`standard` / `high`).
- On the last review attempt (`MAX_ATTEMPTS` = 3, passed as `--attempt 3`
  to `scripts/factory.py payload`), the payload overrides the header pair
  to `- Model step: step-up` and `- Reasoning effort: high`.

If the user explicitly lifts the cap via `review rework --override`, keep
the step-up model assignment on that override attempt as well.

## Per-harness handling

| Harness | Generated / installed def | How the session applies the payload pair |
|---|---|---|
| **Factory Droid** | `model: inherit` on every def (a guessed Factory model ID is a load error); `model-step:` and `effort:` omitted | Model step and reasoning effort ride the Task call's `complexity` argument. Pass `complexity` explicitly on every Task call — never omit it:<br>- `Model step: step-up` → `complexity: heavy`<br>- Otherwise, `Reasoning effort: high` or `medium` → `complexity: medium`; `low` → `complexity: light`<br>Use `explorer` with an explicit `complexity` tier for read-only roles (`factory-researcher`, `factory-reviewer-*`, `factory-validator`) and `worker` with an explicit `complexity` tier for write-capable roles (`factory-spec-writer`, `factory-test-writer`, `factory-builder`). Never configure `medium` as a GLM reasoning effort value in Droid's `subagentModelSettings` (use `low`, `high`, or `max`). |
| **omp** | `model: "@smol"` for `economy` (`model: sonnet`), no `model` line for `standard` (`model: inherit`), `model: "@slow"` (quoted) for `step-up` (`model-step: step-up`); `thinking-level: <low\|medium\|high>` matching `effort:` | The def aliases carry the brief's defaults; `@slow` is omp's comprehensive role alias, not a guaranteed one-step-up above every session model. When a payload overrides the brief's step (builder last attempt), pass the override on the spawn call if supported, or spawn a general-purpose agent on the stronger model. |
| **Claude Code** | Briefs are byte-copied to `~/.claude/agents/`; `model:` and `effort:` are honoured, `model-step:` is inert (ignored) | For `step-up` (from `model-step: step-up` or the builder last-attempt override), pass the stronger model alias at spawn time with the payload's `effort` — or, if the spawn call cannot override a registered type's model, spawn a general-purpose agent on the stronger model with the full brief. |
| **Byte-copy / Antigravity (agy)** | Root `agents/` personas are byte-verbatim copies of the briefs; `model-step:` and `effort:` carry verbatim and are inert | Apply the payload pair at spawn time if the harness supports model/effort overrides; otherwise spawn a general-purpose agent on the stronger model for `step-up`. |
| **OpenCode, Kilo, ZCode, Codex, Gemini CLI** | Not expressible in a def: OpenCode and Kilo omit `model:`, `model-step:`, and `effort:` (Kilo never forwards unknown keys to the provider); ZCode, Codex, and Gemini CLI ship no kit agent defs | The session honours the payload pair through its own spawn-time model and effort pick, or by spawning a general-purpose agent on the stronger model for `step-up`. |

## Inline sessions

When a role runs inline in the orchestrator session — on a harness without
subagent dispatch — a `step-up` role requires a step-up session. If the
session itself is not running on a stronger model, the inline role runs on
whatever model the session holds.
