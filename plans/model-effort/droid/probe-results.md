# Droid tier-block probe results (M4 F4.1)

_Run 2026-12-02 on branch `kit/model-step-effort-landing` (non-persistent probe only). Nothing under `$HOME` was modified (`~/.factory/settings.json` remained untouched at its pre-probe mtime `Dec 1 22:22`). All temporary files under `/tmp/sdk-model-effort/` (including `probe-settings.json`) were deleted on completion. No API key, token, or base URL was read or printed._

## Verdict

**PASS** — every core check passed unambiguously on Droid's own session records (both model and reasoning effort verified directly off disk, never from agent self-report). Ready for F4.2 (saving `subagentModelSettings` to `~/.factory/settings.json` using this machine's `custom:glm-5.4` ID).

## Environment & machine-local findings

- **Droid CLI**: `1.24.0` (macOS `darwin 27.2.0 arm64`)
- **Custom model IDs (`droid exec --help`)**:
  - `custom:glm-5.4` — `GLM-5.4 [Z.AI Coding Plan]` (`baseModelId: glm-5.3`)
  - `custom:glm-5.3` — `GLM-5.3 [Z.AI Coding Plan]` (`baseModelId: glm-5.3`)
  - `custom:glm-5.3-flash` — `GLM-5.3-Flash [Z.AI Coding Plan]` (`baseModelId: glm-5.3-flash`)
  - **Note for F4.2**: these machine-local IDs are `custom:glm-5.4` / `custom:glm-5.3` / `custom:glm-5.3-flash`, not the `custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0` IDs from the memo's earlier machine. F4.2 must write `custom:glm-5.4` for all three `*Model` keys.
- **Pre-probe `~/.factory/settings.json` top-level keys**: `customModels`, `hasSeenMissionOnboarding`, `logoAnimation`, `trustedFolders` (no `subagentModelSettings`, no top-level `model` or `reasoningEffort`).
- **`droid exec` tool gate**: `Task` is `status: blocked` in default read-only mode, `--auto low`, and `--auto medium`. Either `--auto high` or `--auto low --only-tools Task` enables `Task`. Note that `--only-tools Task` propagates `"restrictToolIds": ["Task"]` to spawned subagents (fine for no-tool `OK` probes; for tool-using subagents like `explorer` with a real brief, use `--auto high` without `--only-tools Task`).

---

## Step 0 — Record discovery

Ran one trivial `worker` spawn from scratch dir `/tmp/sdk-model-effort/scratch`:

- Command: `droid exec --cwd /tmp/sdk-model-effort/scratch --auto low --only-tools Task -m custom:glm-5.4 -r low -o stream-json ...`
- Parent session: `dc2d0eea-40f4-484e-91d4-74ec5559d4d1` (`model: custom:glm-5.4`, `reasoning_effort: low`)
- Subagent session: `bc34927d-3132-4ccb-8410-981b9d98540d`

**Where Droid stores subagent records (closes memo § 9 item 5):**

- Path: `~/.factory/sessions/<sanitized-cwd>/<session_id>.settings.json` and `~/.factory/sessions/<sanitized-cwd>/<session_id>.jsonl`
- `<session_id>.settings.json` records:
  - `"model"` (resolved model ID, e.g. `"custom:glm-5.4"`)
  - `"reasoningEffort"` (resolved reasoning effort, e.g. `"low"`, `"high"`, `"max"`)
  - `"tags"` linking `callingSessionId`, `callingToolUseId`, and `rootTurnId`
  - `"disabledToolIds"`, `"restrictToolIds"`, `"systemPrompt"`, `"autonomyMode"`
- `<session_id>.jsonl` records:
  - Invocation user message header: `Subagent type: <type>` and `Task complexity: <resolved tier>`
  - Every assistant message carries both `"modelId"` and `"reasoningEffort"` (enabling per-turn verification, including on resumed sessions)

Both **model and reasoning effort** are verifiable directly from Droid's own on-disk records.

---

## Core probe (Steps 1–2)

### Probe settings file (`/tmp/sdk-model-effort/probe-settings.json`, deleted after run)

```json
{
  "subagentModelSettings": {
    "lightModel": "custom:glm-5.4",
    "lightReasoningEffort": "low",
    "mediumModel": "custom:glm-5.3",
    "mediumReasoningEffort": "high",
    "heavyModel": "custom:glm-5.4",
    "heavyReasoningEffort": "max"
  }
}
```

### Invocation

```text
droid exec --cwd /tmp/sdk-model-effort/scratch --auto low --only-tools Task \
  --settings /tmp/sdk-model-effort/probe-settings.json \
  -m custom:glm-5.4 -r low -o stream-json <prompt>
```

Prompt asked for three sequential `worker` calls (one at a time, waiting for completion between calls), each replying `OK` with no tools: Call 1 `complexity="medium"`, Call 2 `complexity="heavy"`, Call 3 `complexity` omitted.

- Parent session: `9151838d-c1d7-4c63-a2c5-a035dad6e0d7`
  - `.settings.json`: `model='custom:glm-5.4'`, `reasoningEffort='low'`
  - `.jsonl`: all 7 assistant turns `modelId='custom:glm-5.4'`, `reasoningEffort='low'`

### Results (read from stream-json `tool_call.parameters` + subagent `.settings.json` + `.jsonl`)

| Call | Passed `complexity` (stream-json) | Subagent `session_id` | `.jsonl` invocation `Task complexity` | `.settings.json` `model` / `reasoningEffort` | `.jsonl` assistant `modelId` / `reasoningEffort` | Expected | Result |
|---|---|---|---|---|---|---|---|
| 1 | `"medium"` | `86a20918-365b-411d-a3bf-63e20a2da129` | `medium` | `custom:glm-5.3` / `high` | `custom:glm-5.3` / `high` | `custom:glm-5.3` / `high` | **PASS** |
| 2 | `"heavy"` | `863eebc4-f3f3-41a7-828b-168f2e96859c` | `heavy` | `custom:glm-5.4` / `max` | `custom:glm-5.4` / `max` (emitted `thinking` + `text`) | `custom:glm-5.4` / `max` | **PASS** |
| 3 | *(omitted — no key)* | `0c48d1d2-8fef-4bff-9a3a-e361b5f8ccd9` | `medium` | `custom:glm-5.3` / `high` | `custom:glm-5.3` / `high` | `custom:glm-5.3` / `high` | **PASS** |

What this proves:
1. `subagentModelSettings` accepts `custom:` BYOK model IDs (`custom:glm-5.3`, `custom:glm-5.4`) and routes the `medium` tier to both the configured model and effort (Call 1).
2. The `heavy` tier routes reasoning effort (`max`) even when the configured model (`custom:glm-5.4`) matches the parent session's model (`custom:glm-5.4` @ `low`), confirming explicit `*ReasoningEffort` prevents effort collapse (Call 2).
3. Built-in `worker` with `complexity` omitted resolves to the `medium` tier, not parent inherit (Call 3).

---

## Follow-up probes (cheap checks from § 10 / memo § 9)

### Check A — `explorer` with a full kit brief + omitted `complexity` default

- Command: `droid exec --cwd /tmp/sdk-model-effort/scratch-explorer --auto high --settings /tmp/sdk-model-effort/probe-settings.json -m custom:glm-5.4 -r high -o stream-json -f <prompt-file>`
  - Parent set to `custom:glm-5.4` @ `high` so all three tiers (`light` = `5.4 @ low`, `medium` = `5.3 @ high`, `heavy` = `5.4 @ max`) are distinguishable from the parent.
- Parent session: `9bb06515-1d19-4cbd-a41e-138f6f63bd92` (`custom:glm-5.4` @ `high`)
- **Call A1** (`subagent_type="explorer"`, `complexity="heavy"`, 5,882-char prompt = full body of `skills/spec-design/agents/auditor.md` with frontmatter stripped + contract-mode payload pointing at a scratch `Tier: tiny` `spec.md` containing seeded auth/no-threat-model and untestable-FR defects):
  - Subagent `session_id`: `341b3edc-f5df-43e4-af56-b59ab88e196a`
  - `.settings.json`: `model='custom:glm-5.4'`, `reasoningEffort='max'`
  - `.jsonl`: `Task complexity: heavy`; all 3 assistant turns `modelId='custom:glm-5.4'`, `reasoningEffort='max'`
  - Output quality: **no degradation**. Followed the brief's exact format (`digest: BLOCK 3 · WARN 1 · NIT 0 · worst: ...`, verbatim quotes, numbered findings), caught the missing threat model at `Tier: tiny` and named `migrate.py grow`, caught literal plaintext password wording, untestable FR-2, and missing login failure paths.
  - **Tool-enforcement nuance**: `explorer`'s `disabledToolIds` blocks all file-mutation and agent-spawning tools (`Edit`, `ApplyPatch`, `Create`, `Task`, `SpawnAgent`, `SendMessage`, `AskUser`, etc.), **but leaves `Execute` enabled** (in this run it issued `Read` on `spec.md` plus two read-only `Execute` commands: `ls -la` and `find`). Thus `explorer` enforces no file-edit tools at the tool-list level, while shell read-only discipline relies on `explorer`'s system prompt (`PROHIBITED from editing, creating, deleting, and moving files`) and autonomy level — unlike a custom brief's `disallowedTools: [Bash]`.
- **Call A2** (`subagent_type="explorer"`, `complexity` omitted in `tool_call.parameters`, prompt `Reply with exactly the word OK. Do not call any tool.`):
  - Subagent `session_id`: `4d53ac07-b11c-4989-b857-cbc721352c95`
  - `.settings.json`: `model='custom:glm-5.4'`, `reasoningEffort='low'`
  - `.jsonl`: `Task complexity: light`, assistant `modelId='custom:glm-5.4'`, `reasoningEffort='low'`
  - **PASS** — confirms `explorer` defaults to `light` (`5.4 @ low`, distinct from parent `5.4 @ high`) when `complexity` is omitted, and follows explicit `complexity="heavy"` (`5.4 @ max`) when passed.

### Check B — Project `<project>/.factory/settings.local.json` honoured

- Setup: fresh git repo at `/tmp/sdk-model-effort/scratch-proj` with `.factory/settings.local.json` containing the probe's `subagentModelSettings`.
- Command: `droid exec --cwd /tmp/sdk-model-effort/scratch-proj --auto low --only-tools Task -m custom:glm-5.4 -r low -o stream-json` (NO `--settings` flag).
- Parent session: `3e0d3f33-50ff-41ad-84fb-d2bac9132759` (`custom:glm-5.4` @ `low`)
- Subagent (`worker`, `complexity="medium"`): `6778fe76-b15e-4d22-88fb-0fcf2cce3108`
  - `.settings.json`: `model='custom:glm-5.3'`, `reasoningEffort='high'`
  - `.jsonl` assistant: `modelId='custom:glm-5.3'`, `reasoningEffort='high'`
- **PASS — HONOURED.** Project-level `.factory/settings.local.json` is merged and honoured for `subagentModelSettings`.

### Check C — Resumed-subagent re-resolution

- Command: `droid exec --cwd /tmp/sdk-model-effort/scratch --auto low --only-tools Task --settings /tmp/sdk-model-effort/probe-settings.json -m custom:glm-5.4 -r low -o stream-json`
- Parent session: `27ef8785-225f-430d-a9d0-c99ceb27b6ab` (`custom:glm-5.4` @ `low`)
- Subagent (`worker`): `561da3ba-f772-4580-98d4-5ee93f78699a`

| Turn | Call parameters (stream-json) | `.jsonl` assistant `modelId` | `.jsonl` assistant `reasoningEffort` | Output |
|---|---|---|---|---|
| 1 | initial spawn, `complexity="medium"` | `custom:glm-5.3` | `high` | `OK1` |
| 2 | `resume=S`, `complexity="heavy"` | `custom:glm-5.3` | `high` | `OK2` |
| 3 | `resume=S`, `complexity` omitted | `custom:glm-5.3` | `high` | `OK3` |

- Final `.settings.json`: `model='custom:glm-5.3'`, `reasoningEffort='high'`.
- **Finding (closes memo § 9 item 6 / Hazard #6)**: **Resuming a subagent does NOT re-resolve model or reasoning effort**, even when a different `complexity` is passed on the `resume` call. The subagent keeps its initial session's resolved `(model, reasoningEffort)` across all resumed turns.
  - **Kit implication**: resuming a `medium` developer across fix rounds 2–3 automatically preserves round 1's tier, **and stepping up to `heavy` (developer round 4) MUST spawn a fresh subagent session — never `resume`**.

---

## Summary of closed unverified items (for HARNESS-FACTS / F4.2)

1. `subagentModelSettings` accepts `custom:` BYOK IDs and honours both model and explicit `*ReasoningEffort` even when the tier uses the parent session's model (**verified**).
2. Subagent resolved `model` and `reasoningEffort` are stored on disk in `~/.factory/sessions/<sanitized-cwd>/<session_id>.settings.json` and per-turn in `<session_id>.jsonl` (**verified**).
3. Built-in defaults: `worker` defaults to `medium`; `explorer` defaults to `light` (**verified**).
4. `explorer` accepts explicit `complexity` (`heavy` → `5.4 @ max`), handles a full kit brief without degrading, blocks all edit/spawn tools, but keeps `Execute` enabled (**verified**, with tool caveat).
5. Project-level `<project>/.factory/settings.local.json` is honoured for `subagentModelSettings` (**verified**).
6. Resumed subagents do **not** re-resolve model or effort when `complexity` changes on `resume` (**verified** — fresh spawn required for step-up).
