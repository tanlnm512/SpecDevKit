# Droid `subagentModelSettings` save & live verification (M4 F4.2)

_Run 2026-12-02 on branch `kit/model-step-effort-landing`. Follow-up to `plans/model-effort/droid/probe-results.md` (F4.1). No API key, token, or base URL was read or printed. Temporary scratch files under `/tmp/sdk-model-effort/save-verify/` were deleted on completion._

## Verdict

**PASS** — `~/.factory/settings.json` was backed up, updated with the six `subagentModelSettings` keys using this machine's verified `custom:glm-5.4` ID, validated as clean JSON, and verified with two real kit spawns (`medium` and `heavy` tiers) reading directly from `~/.factory/settings.json` (no `--settings` flag). Both tiers resolved to the configured model and reasoning effort on Droid's own session records under `~/.factory/sessions/`.

---

## Settings save & validation

- **Backup**: `~/.factory/settings.json` → `~/.factory/settings.json.bak-2026-12-02` (1,754 bytes)
- **Written block** (`subagentModelSettings` in `~/.factory/settings.json`):

```json
{
  "lightModel": "custom:glm-5.4",
  "lightReasoningEffort": "low",
  "mediumModel": "custom:glm-5.4",
  "mediumReasoningEffort": "high",
  "heavyModel": "custom:glm-5.4",
  "heavyReasoningEffort": "max"
}
```

- **Read-back validation**: Valid JSON; top-level keys `['customModels', 'hasSeenMissionOnboarding', 'logoAnimation', 'subagentModelSettings', 'trustedFolders']`; all six `subagentModelSettings` keys matched verbatim.

---

## Live kit spawns (no `--settings` flag — reading `~/.factory/settings.json`)

Both runs executed from `/tmp/sdk-model-effort/save-verify` with parent session pinned to `-m custom:glm-5.4 -r low` (`--auto high -o stream-json`) so that both `medium` (`high` effort) and `heavy` (`max` effort) are distinguishable from the parent session's `low` effort.

| Tier | Kit payload | Parent session (`model` / `reasoningEffort`) | Subagent `session_id` | `.jsonl` `Task complexity` | `.settings.json` `model` / `reasoningEffort` | `.jsonl` assistant turns | Expected | Result |
|---|---|---|---|---|---|---|---|---|
| `medium` | `spec-discover` panelist (`minimalist` lens, `- Model step: standard`, `- Reasoning effort: high`, `skills/spec-discover/agents/panelist.md`) | `ee5c926c-84ea-4afc-a855-6d6a84029f06` (`custom:glm-5.4` / `low`, 5 turns) | `d4232e64-5529-4828-8cba-ce190c459995` (`explorer`) | `medium` | `custom:glm-5.4` / `high` | 3 turns, all `('custom:glm-5.4', 'high')` | `custom:glm-5.4` / `high` | **PASS** |
| `heavy` | `spec-review` correctness lens (`- Model step: step-up`, `- Reasoning effort: high`, `skills/spec-review/agents/spec-review-correctness.md`, seeded off-by-one diff) | `5cd30599-6eb6-4470-a4f8-7bf7345bc0b1` (`custom:glm-5.4` / `low`, 3 turns) | `088b3bdf-ad9c-4295-8d27-3a7530d7ff85` (`explorer`) | `heavy` | `custom:glm-5.4` / `max` | 3 turns, all `('custom:glm-5.4', 'max')` | `custom:glm-5.4` / `max` | **PASS** |

Notes:
- Session records live under `~/.factory/sessions/-private-tmp-sdk-model-effort-save-verify/<session_id>.{settings.json,jsonl}`.
- In the `medium` run, the parent cancelled an initial spawn (`60579733-3959-4f65-8aa4-5f212fa3f942`, 0 turns, also resolved to `custom:glm-5.4` / `high`) because it had altered a word in the prompt, then respawned verbatim (`d4232e64-5529-4828-8cba-ce190c459995`), which returned the `minimalist` digest (`angle: The Minimalist`, `pitch: ...`).
- In the `heavy` run, `088b3bdf-ad9c-4295-8d27-3a7530d7ff85` opened with `tools: Read, LS, Execute, Grep, Glob, ToolSearch, Skill` and caught the seeded 1-indexed pagination off-by-one defect (`start = page * page_size`) at high severity.
