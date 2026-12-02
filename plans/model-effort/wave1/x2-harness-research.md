# Harness research: per-agent model and effort fields (external docs, fetched 2026-12-01)

External research. Nothing below is verified in-repo; everything comes from the
official docs named in each row, fetched 2026-12-01, except rows marked
**local** (read on this machine with `droid exec --help` / the owner's
`~/.factory/settings.json`, secrets redacted) or **3rd-party** (search snippet
only). Confidence labels: **stated** = in the official docs; **local** = read
on this machine; **inferred** = my reading of two or more stated facts;
**unverified** = not confirmed from an official page.

Repo edits: none. Local reads: `tools/omp-defs.py` (grep), `tools/agent-defs.py`
(lines 150-189).

---

## Per-harness findings

### Factory Droid

Model resolution for a subagent, in the docs' own order: (1) a `model` pinned in
the droid frontmatter wins and "bypasses complexity routing"; (2) when the
droid's model is `inherit` and the parent passes `complexity`, the tier maps to a
model through the user's `/settings` > Subagents routing; (3) otherwise the
parent session's active model and reasoning effort; (4) an unavailable pin goes
to `modelFallbacks`, else "Task returns an error without starting the subagent".
[stated: custom-droids]

| field | valid values | default | per-call override? | source URL | fetched | confidence |
| --- | --- | --- | --- | --- | --- | --- |
| Task `complexity` (optional arg) | `light` \| `medium` \| `heavy` | built-in `worker` = `medium`, `explorer` = `light`; a custom droid with no `complexity` gets no tier and falls to the parent | this **is** the per-call control; "When set, model selection follows your configured complexity-to-model routing in settings" | https://docs.factory.ai/cli/configuration/custom-droids | 2026-12-01 | stated |
| Task tool arguments | `subagent_type` (required), `description` (required), `prompt` (required), `image_paths`, `complexity`, `resume` | — | no `model` or `effort` argument exists on the Task tool | same | 2026-12-01 | stated |
| `subagentModelSettings.lightModel` / `mediumModel` / `heavyModel` | "Any available model ID or `inherit`" (string) | `inherit` for every tier | n/a (user setting; also settable org-wide) | https://docs.factory.ai/cli/configuration/settings | 2026-12-01 | stated |
| `subagentModelSettings.lightReasoningEffort` / `mediumReasoningEffort` / `heavyReasoningEffort` | model-dependent: `none`, `dynamic`, `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` | Parent/model default | n/a | same | 2026-12-01 | stated |
| Tier <-> effort rule | — | — | "`inherit` (the default) means the subagent uses the spawning session's active model and reasoning effort"; "a routed tier preserves the parent's active effort when it uses the same model; if it switches models, it uses the routed model's default. Explicit efforts are clamped to what the selected model supports" | same | 2026-12-01 | stated |
| Tier target: Auto Model router | a tier may map "to a specific model (with an optional reasoning effort) or to the Auto model router" | — | BYOK entries join the router only with `useInRouter: true` and `modelPolicy.allowFactoryRouterByok`; Auto Model "supports reasoning: No" | custom-droids; https://docs.factory.ai/docs/model-independence/byok ; local `droid exec --help` | 2026-12-01 | stated / local |
| Droid frontmatter `model` | `inherit` (default) \| a public model ID from Models \| for BYOK: "copy the exact `custom:` ID from Custom Models in `droid exec --help`"; "The `custom:<model>` shorthand does not resolve unless it is the model's listed ID" | `inherit` | a def pin wins over per-call `complexity` | custom-droids | 2026-12-01 | stated |
| Invalid `model` id in a def | — | — | "`DroidValidator` reports errors (invalid names, unknown models, unknown or forbidden tools) ... when a file loads"; "If a BYOK entry sets `id: plain-id` and the droid pins `model: plain-id`, the child treats the ID as unknown and selects an allowed model instead. Use an ID starting with `custom:` in both places" | custom-droids | 2026-12-01 | stated |
| Droid frontmatter `reasoningEffort` | "`low`, `medium`, or `high` for models that support it. Ignored when `model` is `inherit`, and must be compatible with the selected model" | none | overridden by nothing at the call level (no effort arg on Task) | custom-droids | 2026-12-01 | stated (note: the def field is documented as low/medium/high only; `xhigh`/`max` appear only in settings) |
| Droid frontmatter `complexity` | **not a documented field** — the field table lists `name`, `description`, `model`, `reasoningEffort`, `tools`, `mcpServers` only | — | — | custom-droids | 2026-12-01 | not found in official docs |
| Session `reasoningEffort` (settings.json) | model-dependent: `none`, `dynamic`, `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` | model-dependent default | CLI `-r, --reasoning-effort <level>`; Spec-mode variant `sessionDefaultSettings.specModeReasoningEffort` | settings; local `droid exec --help` | 2026-12-01 | stated / local |
| Custom-model effort (BYOK) | `customModels[].reasoningEffort`: "Default reasoning effort for a model Droid doesn't recognize. Setting it also offers `off`, `low`, `medium`, and `high` in the model selector. When `model` or `baseModelId` matches a built-in model, that model's levels and default apply instead"; `baseModelId`: "ID of the built-in model this entry serves ... Droid applies that model's reasoning levels" | — | — | https://docs.factory.ai/docs/model-independence/byok | 2026-12-01 | stated |
| Built-in GLM reasoning levels | `GLM-5.3`: supported `[low, high, max]`, default `max`; `GLM-5.3-Flash`: `[low, high, max]`, default `high`; `GLM-5.2`: `[off, high, max]`, default `high` | — | — | https://docs.factory.com/docs/models ; local `droid exec --help` "Model details" | 2026-12-01 | stated / local (both agree) |
| Owner's custom-model IDs | `custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0`, `custom:GLM-5.3-[GLM-Coding-Plan-Global]---Openai-0`, `custom:GLM-5.3-Flash-[GLM-Coding-Plan-Global]---Openai-0` | — | usable as a def `model` pin | local `droid exec --help` "Custom Models" | 2026-12-01 | local |
| Owner's `customModels` entries (redacted) | glm-5.4 entry: `model: glm-5.4`, `provider: generic-chat-completion-api`, `baseModelId: glm-5.3`, `maxOutputTokens: 131072`, `noImageSupport: false`; glm-5.3 entry: `model: glm-5.3`, same provider, `maxOutputTokens: 131072`; flash entry: `model: glm-5.3-flash`, same provider, `maxOutputTokens: 131072`. Top-level keys: `customModels`, `hasSeenMissionOnboarding`, `logoAnimation`, `trustedFolders` only | — | — | local `~/.factory/settings.json` | 2026-12-01 | local |
| Per-process settings | `--settings <path>`: "Path to runtime settings file merged for this process only"; `settings.local.json` beside `settings.json` at user or project level | — | yes, per `droid exec` run | local help; settings | 2026-12-01 | stated / local |
| Missions (not Task) | `missionModelSettings.workerModel` / `workerReasoningEffort` / `validationWorkerModel` / `validationWorkerReasoningEffort`, `missionOrchestratorModel`, `missionOrchestratorReasoningEffort`; CLI `--worker-model`, `--worker-reasoning-effort`, `--validator-model`, `--validator-reasoning-effort` | Inherits / model default | per mission run | settings; local help | 2026-12-01 | stated / local |

**Droid, other ways to pick a model for one spawn (P1-d):** (i) `complexity` +
the routing table; (ii) a named custom droid whose frontmatter pins `model` (this
is the only def-level pin, and for BYOK it needs the machine-specific `custom:`
ID, so it is not shippable in a kit); (iii) the Auto Model router as a tier
target; (iv) `modelFallbacks` `{ "<modelId>": "<fallbackModelId>" }` for
unavailable pins. There is no `model` argument on the Task tool. [stated]

**Droid, reasoning effort on custom chat-completion models (P1-e):** effort is
settable per session (`reasoningEffort`), per Spec-mode session, per complexity
tier, per mission worker, and per custom-model entry. For the owner's entries,
the docs' matching rules give: glm-5.4 entry (`baseModelId: glm-5.3`) -> GLM-5.3's
levels `low/high/max`, default `max`; glm-5.3 entry (`model` matches built-in
`glm-5.3`) -> `low/high/max`, default `max`; glm-5.3-flash entry -> `low/high/max`,
default `high`. [inferred from the BYOK + Models sentences above; the help's
"Model details" block lists built-ins only, not the custom entries] How Droid
puts an effort level on the wire for a `generic-chat-completion-api` provider is
**not documented** in the fetched pages.

### Claude Code

Model precedence, in the docs' order: (1) the per-invocation `model` parameter
("On an Agent tool call, the parameter takes a model alias, not a full model ID
or `inherit`"); (2) the `model` field in the definition, including `inherit`;
(3) `CLAUDE_CODE_SUBAGENT_MODEL`; (4) the main conversation's model (or the
spawning subagent's, for nested). [stated: sub-agents]

| field | valid values | default | per-call override? | source URL | fetched | confidence |
| --- | --- | --- | --- | --- | --- | --- |
| frontmatter `model` | `sonnet`, `opus`, `haiku`, `fable`, "a full model ID such as `claude-opus-5-5`", or `inherit` | when omitted: the model order above (i.e. the parent's model) | yes: per-invocation `model` param, alias only; `CLAUDE_CODE_SUBAGENT_MODEL` + `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` forces one model on every subagent (then def `model` and the per-call param are ignored) | https://code.claude.com/docs/en/sub-agents (and `/sub-agents.md`) | 2026-12-01 | stated |
| Family-alias semantics | "With a family alias such as `opus` ... the subagent runs on its parent conversation's model in two cases: Same family ...; Unknown family" | — | — | same | 2026-12-01 | stated |
| Context variants | `sonnet[1m]`, `opus[1m]` documented for `/model` / `--model` ("No effect when `sonnet` already resolves to Sonnet 5.5 or Sonnet 5 with their native 1M window") | — | — | https://code.claude.com/docs/en/model-config.md | 2026-12-01 | stated for `/model`; **not stated** for subagent frontmatter (the sub-agents page lists aliases and full IDs only) |
| frontmatter `effort` | "`low`, `medium`, `high`, `xhigh`, `max`; available levels depend on the model. Overrides the session effort level, but not the `CLAUDE_CODE_EFFORT_LEVEL` environment variable" | none set -> (1) `CLAUDE_CODE_EFFORT_LEVEL`; (2) the spawning subagent's effort or a turn-level effort; (3) `CLAUDE_CODE_SUBAGENT_EFFORT`; else the session level if on the main conversation's model, otherwise not applied | yes: per-invocation `effort` param (Claude Code >= v2.1.292) "overrides the `effort` field and stays in effect when the subagent is resumed"; `CLAUDE_CODE_EFFORT_LEVEL` beats both | sub-agents | 2026-12-01 | stated |
| Extended thinking | "Subagents inherit your main conversation's extended thinking configuration. There is no per-subagent thinking setting." | — | — | sub-agents | 2026-12-01 | stated |
| `fable` alias | "the most capable models in Claude Code"; resolves to Fable 5.2 except Fable 5 in apps-gateway sessions | not the account default on any plan | — | model-config.md | 2026-12-01 | stated |
| Org cap | `maxEffortLevel` managed setting caps effort on the client | — | — | model-config.md | 2026-12-01 | stated (grep hit only) |

Note: a GitHub issue (anthropics/claude-code#91415, 2026-09-02, search snippet
only) reported `effort` as implemented-but-undocumented; the page fetched today
documents it, so that gap is closed.

### omp (Oh My Pi)

Role aliases expand through `settings.modelRoles` (configured in `config.yml`,
not `models.yml`). Chat roles: `default`, `smol`, `slow`, `vision`, `plan`,
`commit`, `tiny`, `memory`, `task`, `advisor`. "Unset `smol` and `slow` inherit
an explicitly configured `default` before their built-in priority lists."
[stated: models.md "Role aliases and settings"]

| field | valid values | default | per-call override? | source URL | fetched | confidence |
| --- | --- | --- | --- | --- | --- | --- |
| agent frontmatter `model` | "one selector, CSV, or an array. Entries are tried in order after role aliases are expanded"; a role alias like `@smol`, `@slow`, `@default` (quote `@` in YAML) or `provider/model-id`; optional `:level` suffix | omitted -> parent's active model, then its configured/default fallback | per-call `model` exists but is **off by default** (`task.perCallModel: off`: a call passing `model` fails preflight); when enabled it must be exactly one `provider/model-id[@upstream][:level]` (no aliases) and must be operator-approved | https://raw.githubusercontent.com/can1357/oh-my-pi/main/docs/task-agent-discovery.md ; https://raw.githubusercontent.com/can1357/oh-my-pi/main/docs/models.md | 2026-12-01 | stated |
| Task-dispatch model precedence | (1) `task.agentModelOverrides[agentName]`; (2) the agent frontmatter `model` list; (3) the parent's active model, then its configured/default fallback | — | an approved per-call `model` replaces steps 2 and 3 | task-agent-discovery.md | 2026-12-01 | stated |
| agent frontmatter `thinking-level` (alias `thinking`) | "`selects the agent's configured effort"`; the selector-suffix vocabulary is `off\|minimal\|low\|medium\|high\|xhigh\|max\|auto\|inherit`; a custom model's `thinking.efforts` are ordered `minimal\|low\|medium\|high\|xhigh\|max` | model's default | coarse per-call `effort` hint `lo` \| `med` \| `hi` only when `task.enableEffort` (default `false`) exposes it; "OMP maps that hint to the selected model's lowest, middle, or highest supported effort, then clamps it to `task.maxEffort` (default `max`)" | task-agent-discovery.md ; models.md | 2026-12-01 | stated (the frontmatter field's own token list is not separately enumerated) |
| User-tagged model agents | `^provider/model:level` mention creates a session agent (`m1`, `m2`, ...) with that model and level | — | yes, per mention (user-driven, not model-driven) | task-agent-discovery.md | 2026-12-01 | stated |
| Foreign Claude-format agents | "Direct cross-harness roots such as `.claude/agents`, and `.codex/agents` are intentionally skipped"; "Claude-dialect plugin agents discard their frontmatter `model` so Claude aliases are not misread as OMP selectors" | — | — | task-agent-discovery.md | 2026-12-01 | stated |

### OpenCode

| field | valid values | default | per-call override? | source URL | fetched | confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| agent `model` | `provider/model` with an optional `#variant` (e.g. `anthropic/claude-sonnet-5-5#high`); JSON also accepts `{ providerID, model, variant }` | "A subagent uses its configured model, or inherits the parent session's model when none is configured" (omission = inherit; no `inherit` keyword is documented for V2) | **no**: the `subagent` tool takes the agent ID, a `description`, and a `prompt` only | https://opencode.ai/docs/agents/ ; https://opencode.ai/docs/tools/ | 2026-12-01 | stated |
| effort | a named `#variant` of the model ("Names such as `low`, `high`, and `max` are not available for every model, and an unknown variant produces a model-resolution error"); or `settings.reasoningEffort` on a provider/model entry; variants definable in `variants[]` or via `capabilities.reasoning.effort[]` | provider/model default | no (per agent def, run, session, or command) | https://opencode.ai/docs/models/ | 2026-12-01 | stated |
| `mode` | `primary` \| `subagent` \| `all` | `primary` for a new custom agent | — | agents | 2026-12-01 | stated |

### Kilo

| field | valid values | default | per-call override? | source URL | fetched | confidence |
| --- | --- | --- | --- | --- | --- | --- |
| agent `mode` | `"subagent"` \| `"primary"` \| `"all"` | `all` for custom agents | — | https://kilo.ai/docs/customize/custom-subagents | 2026-12-01 | stated |
| agent `model` | string `provider/model-id` (e.g. `anthropic/claude-sonnet-4-20250514`) | "If not set, subagents inherit the model of the invoking primary agent" | not found on this page (the Task tool page was not fetched) | same | 2026-12-01 | stated / not found |
| reasoning effort | no dedicated field: "Any additional options not listed above are passed through to the model provider, allowing you to use provider-specific parameters like `reasoningEffort` for OpenAI models" | provider default | not found | same | 2026-12-01 | stated (example only) |
| location | Global `~/.config/kilo/agents/`, project `.kilo/agents/` (both plural in the docs) | — | — | same | 2026-12-01 | stated — see Not found: the generator docstring says `~/.config/kilo/agent` |

### Antigravity (agy)

| field | valid values | default | per-call override? | source URL | fetched | confidence |
| --- | --- | --- | --- | --- | --- | --- |
| agent `model` | a **tier**: `inherit`, `flash`, or `pro` | `inherit` | the parent calls `invoke_subagent`; "The subagent runs using the specified model tier" — the tool's parameters are not listed on this page | https://antigravity.google/docs/subagents/ | 2026-12-01 | stated / not found |
| effort / thinking | no field in the frontmatter table (`name`, `description`, `tools`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy`, `mcpServers`, `skills`/`plugins`) | — | — | same | 2026-12-01 | not found in official docs |
| transient agents | `define_subagent` tool creates a subagent during a session | — | — | same | 2026-12-01 | stated (mention only) |

### zcode

The page documents subagent definitions under `~/.zcode/agents/` and
`<project>/.zcode/agents/` (Markdown + frontmatter, created via Settings ->
Subagents), including per-subagent model and reasoning effort. This is newer
than the kit's premise that zcode registers no agent types.

| field | valid values | default | per-call override? | source URL | fetched | confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| frontmatter `model` | "Inherit" or a specific model (e.g. GLM-5.4 under the Zhipu GLM provider) | Inherit ("the primary Agent's current model"; follows later main-session model switches) | not documented on this page | https://zcode.z.ai/en/docs/subagents | 2026-12-01 | stated / not found |
| frontmatter `thoughtLevel` (camelCase) | reasoning effort; "the options depend on that model" (values not enumerated) | "only applies when a specific model is set; with an inherited model, the primary Agent's reasoning setting is inherited too" | not documented | same | 2026-12-01 | stated / not found |
| built-in / plugin subagents | general-purpose and Explore "support model and reasoning-effort overrides"; plugin subagents accept per-subagent model and effort | Inherit | — | same | 2026-12-01 | stated |
| unknown fields | "camelCase, case-sensitive; unknown fields are silently ignored" | — | — | same | 2026-12-01 | stated |

### Codex (P5)

Custom agents are TOML files under `~/.codex/agents/` or `.codex/agents/`
(`name`, `description`, `developer_instructions` required; `model`,
`model_reasoning_effort`, `model_reasoning_summary`, `model_verbosity`
optional). "If you don't configure a subagent model or `model_reasoning_effort`,
the subagent inherits the parent agent's model and reasoning effort." Resolution
before the file applies: "an explicit spawn value, then the corresponding
`[agents]` default, then the parent's value"; a file that sets `model` or
`model_reasoning_effort` wins over all three. `[agents]` keys:
`default_subagent_model`, `default_subagent_reasoning_effort`. A model chosen
without an effort uses that model's default effort. Per-spawn: "request a
specific model or reasoning effort in your prompt" (an explicit spawn value).
Effort levels named: `ultra`, `max`, `xhigh`, `high`, `medium`, `low`
(model-dependent). [stated: https://developers.openai.com/codex/subagents/, fetched 2026-12-01]

### Gemini CLI (P5)

Subagents are Markdown + YAML frontmatter in `.gemini/agents/*.md` or
`~/.gemini/agents/*.md`. Schema fields: `name`, `description`, `kind`,
`tools`, `mcpServers`, `model`, `temperature`, `max_turns`, `timeout_mins`.
`model`: "Specific model to use (for example, `gemini-3-preview`). Defaults to
`inherit` (uses the main session model)." No effort/thinking field appears in
the schema table. `modelConfigs.overrides[]` can target a subagent by
`overrideScope` with a `modelConfig.generateContentConfig` (the example sets
temperature); whether a thinking level can go there is not shown. Per-spawn
override: not found. [stated: https://github.com/google-gemini/gemini-cli/blob/main/docs/core/subagents.md, fetched 2026-12-01]

---

## Droid + custom GLM models: the concrete routing configuration

**Stated (shape and keys)** — `~/.factory/settings.json` (or
`settings.local.json` beside it), per the settings page's "Subagent model
settings": each tier is a `*Model` string ("Any available model ID or
`inherit`") plus a `*ReasoningEffort` string. The custom-droids page: "when the
droid's model is `inherit` and the parent passes a `complexity` tier, Droid maps
that tier to a model using the routing you configure in `/settings` under
Subagents."

**Stated (IDs)** — for BYOK models a def must use "the exact `custom:` ID from
Custom Models in `droid exec --help`". On this machine those are (local):
`custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0`,
`custom:GLM-5.3-[GLM-Coding-Plan-Global]---Openai-0`,
`custom:GLM-5.3-Flash-[GLM-Coding-Plan-Global]---Openai-0`.

**Inferred** — that `subagentModelSettings.*Model` accepts those `custom:` IDs.
The settings page says only "Any available model ID"; the custom-droids page's
"Unavailable pin" step treats "a pinned `custom:` ID" inside the same resolution
order as routed tiers, and the tiers are editable in the same `/settings` >
Subagents tab as `/model`. Not stated in so many words. Verify with one probe
after saving: open `/settings` > Subagents and confirm each tier shows the GLM
model, then run one `complexity: light` Task and read the model on the subagent.

The configuration the owner asked for (light -> flash, medium -> 5.3, heavy -> 5.4):

```json
{
  "subagentModelSettings": {
    "lightModel": "custom:GLM-5.3-Flash-[GLM-Coding-Plan-Global]---Openai-0",
    "lightReasoningEffort": "low",
    "mediumModel": "custom:GLM-5.3-[GLM-Coding-Plan-Global]---Openai-0",
    "mediumReasoningEffort": "high",
    "heavyModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "heavyReasoningEffort": "max"
  }
}
```

Two facts to weigh before adopting it as written:

1. **`medium` is not a GLM effort level in Droid.** The built-in catalog gives
   GLM-5.3 and GLM-5.3-Flash `low / high / max` (defaults `max` and `high`), and
   the BYOK rules apply those levels to the owner's entries. "Explicit efforts
   are clamped to what the selected model supports" — the clamp target for
   `medium` is not documented. So the kit's low/medium/high effort ladder is, on
   GLM, really low/high/max.
2. **GLM-5.3 costs more plan credits than GLM-5.4** (input multiplier 6.9 vs
   4.6, output 24 vs 16; flash 1.15 / 4) — see the appendix. A "medium -> 5.3"
   tier would spend ~1.5x the credits of the "heavy -> 5.4" tier. Whether 5.3 is
   a step *down* in capability from 5.4 is not stated anywhere I fetched; the
   5.4 page calls it the newer Loop-Transformer model with "stronger reasoning".

A credit-aware alternative (my suggestion, not from the docs): keep 5.4 for both
medium and heavy and separate them by effort —

```json
{
  "subagentModelSettings": {
    "lightModel": "custom:GLM-5.3-Flash-[GLM-Coding-Plan-Global]---Openai-0",
    "lightReasoningEffort": "low",
    "mediumModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "mediumReasoningEffort": "high",
    "heavyModel": "custom:GLM-5.4-[GLM-Coding-Plan-Global]---Openai-0",
    "heavyReasoningEffort": "max"
  }
}
```

**What happens today (owner's file has no routing keys):** every tier is
`inherit`, so `complexity` changes nothing and each subagent runs on the
session's model with the session's effort. Since the glm-5.4 entry carries
`baseModelId: glm-5.3`, and GLM-5.3's default is `max`, the session default
effort on glm-5.4 is most likely `max` — inferred, see Not found. If so, every
kit subagent currently runs glm-5.4 at `max`.

**Operational consequence once tiers are set:** "The built-in `worker` subagent
runs at `medium` complexity and `explorer` at `light`." With no kit droid defs
installed, every kit role spawns as `worker`, so after configuring tiers a
spawn that omits `complexity` lands on the **medium** tier, not on the session
model. The orchestrator must pass `complexity` explicitly on every Task call
for roles to be routed deterministically. [stated + inferred]

**Not supported:** a def-level relative step ("one model up from whatever the
session uses") — Droid has no such value; a def can only `inherit` or pin an
absolute ID. A per-call `model`/`effort` argument on Task — none exists. A
`complexity` key in droid frontmatter — not a documented field.

---

## Provider model ladder appendix

Prices are API list prices per million tokens, input / output, USD. "Plan
mult." is the GLM Coding Plan credit multiplier (input / cached / output), not a
price. Factory multipliers (credits vs a 1x baseline, from
https://docs.factory.com/docs/models) are given only where API prices could not
be extracted.

| provider | frontier | standard | economy | context | price in/out per MTok | source |
| --- | --- | --- | --- | --- | --- | --- |
| Zhipu / GLM (Coding Plan) | GLM-5.4 (plan-supported; "The Model API will be made available upon completion of the security assessment") | GLM-5.3 (older flagship; plan mult. 6.9 / 1.7 / 24 vs 5.4's 4.6 / 1.1 / 16) | GLM-5.3-Flash (plan mult. 1.15 / 0.28 / 4; 50% promo Nov 24-Dec 24) | GLM-5.4: 1M context, 128K max output; GLM-5.3: 1M / 128K; Flash: not fetched | GLM-5.4 API price not published; GLM-5.3 API $1.4 / $4.4 (cached $0.26); GLM-5.3-Flash API $0.15 / $0.50 (cached $0.03); GLM-5.3-FlashX API $0.37 / $1.25 | https://docs.z.ai/devpack/overview ; https://docs.z.ai/guides/overview/pricing.md ; https://docs.z.ai/guides/llm/glm-5.4.md ; https://docs.z.ai/guides/llm/glm-5.3.md (all fetched 2026-12-01) |
| Anthropic | Claude Fable 5.2 (Fable 5.1 and 5: $10 / $50); Claude Opus 5.5 sits below Fable | Claude Sonnet 5.5 (Sonnet 5: $2 / $10) | Claude Haiku 5.5 ($0.50 / $2.50 for prompts over 100K tokens) | 1M for "Claude 4.6 and later models (except Claude Haiku 5.5)"; Haiku 5.5 window not extracted | Fable 5.2 $8 / $40; Opus 5.5 $4 / $20; Sonnet 5.5 $2 / $10; Haiku 5.5 $0.10 / $0.50 | https://platform.claude.com/docs/en/about-claude/pricing.md (fetched 2026-12-01) |
| OpenAI | GPT-6.2 Astra (GPT-6 Astra also listed; price truncated in my extract) | GPT-6.2 Sol / GPT-6.1 Sol | GPT-6 Luna (GPT-6.1 Terra price truncated; GPT-5.3-Codex not extracted) | not extracted | GPT-6.2 Astra $8 / $40 (cached in $0.40); GPT-6.2 Sol $2 / $10; GPT-6.1 Sol $2 / $10; GPT-6 Luna $0.05 / $0.25 | https://developers.openai.com/api/docs/pricing (fetched 2026-12-01; standard-tier block) |
| Google | Gemini 4 Carbon / Argon (promo 0.8x -> 1.6x on 2026-12-01 per Factory) | Gemini 4 Neon (Factory 1.2x; a 3rd-party post calls it "mid-tier between Hydrogen and Carbon") | Gemini 4 Hydrogen (0.6x); Gemini 3.8 Flash (0.3x promo -> 0.6x) | Gemini 4 Neon / Hydrogen / Carbon: 1M tokens, max output 64K / 1M (model cards) | **3rd-party snippets only**: Neon $3 / $15; Carbon and Argon $4 / $20 from Dec 1 (promo $2 / $10); Hydrogen "half of Neon" => $1.5 / $7.5 (inferred). Official page fetched but its tables are not in static HTML. | https://ai.google.dev/gemini/api/docs/pricing (context only); apidog.com, techtimes.com, myclaw.ai via search, 2026-12-01 — unverified |

Coding-plan lineup, confirmed: "All plans support GLM-5.4, GLM-5.3 and
GLM-5.3-Flash" (docs.z.ai/devpack/overview, modified 2026-11-24). The site's
meta description also names GLM-5.3-FlashX, GLM-5.3-FlashX-Legal, GLM-5.2 and
GLM-5-Turbo — unconfirmed for the current plan (not on the overview's Supported
Models line). Plans: Lite / Pro / Max, "Starting at just 18 USD per month",
5-hour and weekly credit caps; off-peak (outside Mon-Fri 14:00-18:00 UTC+8)
charged at 50%.

---

## What this means for the kit

Ladder: economy = cheap alias, standard = inherit, frontier = one step up.
Effort: low / medium / high. "Def" = a generated agent definition; "spawn" =
the Task/spawn call.

| harness | in a generated def? | only at spawn? | not at all? | notes for the generators |
| --- | --- | --- | --- | --- |
| Droid | model: `inherit` only, portably (a pinned step needs the machine-specific `custom:` ID). effort: `reasoningEffort` only together with a pinned model (ignored with `inherit`) | model step + effort together, via `complexity` -> the user's `subagentModelSettings` | a *relative* step in a def; any per-call `model`/`effort` argument; `medium` on GLM (vocabulary is low/high/max) | `render_droid` would need `effort` -> `reasoningEffort` and must emit it only when `model` is not `inherit`. Routing only bites if the user configures tiers; today (all `inherit`) `complexity` is a no-op for model. After tiers exist, `worker` without `complexity` = medium tier, so the orchestrator should always pass `complexity`. |
| Claude Code | all three steps: `model: haiku` (economy), omitted/`inherit` (standard), `opus` or `fable` (frontier); `effort: low\|medium\|high\|xhigh\|max` | per-invocation `model` (alias only) and `effort` (>= v2.1.292) | a *relative* step (a family alias resolves to the parent's version when same-family) | the kit's `model: sonnet` means *standard* here. Already carried as-is. |
| omp | all three steps as **roles**: `@smol` (economy), omitted (standard), `@slow` (frontier); `thinking-level: low\|medium\|high` | per-call `model` and coarse `effort` exist but are off by default (`task.perCallModel`, `task.enableEffort`) | nothing | `tools/omp-defs.py` today: any non-`inherit` model -> `@smol`; only exact `effort: low` -> `thinking-level: low`. Needed: (1) `effort: low\|medium\|high` -> `thinking-level: low\|medium\|high` (all three are valid tokens); (2) a frontier marker -> `@slow`; (3) decide what `model: sonnet` means — as written it becomes omp's *cheap* role, the opposite of its Claude Code meaning. |
| OpenCode | only with a provider-qualified `model: provider/model#variant`; effort rides only as that model's `#variant`. The kit's `sonnet` cannot be turned into one without a provider map. | — | per-call (the `subagent` tool has no model parameter); effort without a model | `render_opencode` emits no model line, which is the documented way to inherit. To carry a step it needs a provider-prefixed ID from the brief (a new field or a mapping table), then `#low\|high\|...` as the variant. |
| Kilo | only with `model: provider/model-id`; effort only as a pass-through provider option (e.g. `reasoningEffort`), documented by example for OpenAI models | not found | per-call (not documented); effort without a model | `render_kilo` same situation as OpenCode. Side flag: docs place agents in `~/.config/kilo/agents/` (plural); the generator docstring says `~/.config/kilo/agent`. |
| Antigravity | economy `flash`, standard `inherit`/omitted, frontier `pro` — a 2-tier named vocabulary, no provider IDs needed | `invoke_subagent` ("the specified model tier"; parameters not listed) | effort (no field); a step above a `pro` session | `TARGETS["agy"]` is `None` today. If the kit ever renders agy defs, the ladder maps directly: economy -> `flash`, standard -> `inherit`, frontier -> `pro`. |
| zcode | the harness now supports defs (`~/.zcode/agents/`, `.zcode/agents/`) with `model` + `thoughtLevel` (effort only with a specific model) | not documented | effort with an inherited model | the kit registers no zcode agent types, so nothing is expressed for kit roles today. The docs no longer force that; it is a kit decision to revisit, not a harness limit. |
| Codex | `model` + `model_reasoning_effort` in TOML; `[agents]` defaults | yes: explicit spawn values in the prompt | a *relative* step | — |
| Gemini CLI | `model` (specific or `inherit`); no effort field | not found | effort | — |

**Which harnesses cannot express "one model step up relative to the brief" at
all?** Read strictly as *relative* (no concrete ID in the def): OpenCode, Kilo,
zcode, Codex and Gemini CLI — their defs take absolute model IDs only, so a
kit-shipped def cannot say "one up"; the step has to come from the spawn call
(Codex) or from the user's own config. Claude Code's family aliases are
semi-relative (same family -> the parent's version, never one above it) and
Antigravity's `pro` is a ceiling. Only omp (`@slow` -> the user's `modelRoles`)
and Droid (`complexity: heavy` -> the user's tiers) can name "a step up" without
a concrete ID, and on Droid only at the spawn call.

**Mapping the generators would need (summary):**
- `tools/omp-defs.py`: carry `effort: medium|high` as `thinking-level:
  medium|high` instead of dropping them; map a frontier marker to `@slow`; stop
  mapping every non-`inherit` model to `@smol`.
- `tools/agent-defs.py`: droid — rename `effort` to `reasoningEffort` and emit
  it only alongside a non-`inherit` `model` (GLM has no `medium`; use
  low/high/max); opencode and Kilo — emit `model` (and effort as variant /
  pass-through) only when the brief carries a provider-qualified ID; agy — a
  renderer could map the ladder to `flash` / `inherit` / `pro` directly.
- The kit's rule "model steps ride the Task call's `complexity`" is confirmed
  as the right lever on Droid, with two caveats the rule does not carry today:
  it does nothing until the user sets `subagentModelSettings`, and it applies
  per tier (three model+effort pairs), not per role.

---

## Not found / unverified

1. Whether `subagentModelSettings.*Model` accepts `custom:` IDs — inferred only
   (checked: settings, custom-droids, byok pages). Probe after saving.
2. How Droid sends a reasoning level to a `generic-chat-completion-api`
   endpoint (request shape) — not found (checked: byok, settings).
3. What `medium` clamps to on a model offering only low/high/max — not found
   (checked: settings).
4. Per-entry effort levels and default for the owner's three custom models —
   the help's "Model details" lists built-ins only; inferred from the
   `baseModelId` / model-name matching rules. The session default on glm-5.4
   being `max` is therefore inferred.
5. Droid frontmatter `complexity` key and the treatment of unknown frontmatter
   keys — not documented (checked: custom-droids).
6. Factory Router behaviour with BYOK models — not fetched (byok gives only
   `useInRouter` + `modelPolicy.allowFactoryRouterByok`).
7. Claude Code: whether `opus[1m]` / `sonnet[1m]` are accepted in subagent
   `model` frontmatter — not stated (documented for `/model` only); behaviour on
   an invalid `effort` value — not found (checked: sub-agents, model-config.md).
8. omp: the `thinking-level` frontmatter field's own token list is not
   enumerated separately; the vocabulary above is the `:thinkingLevel` selector
   suffix. (checked: task-agent-discovery.md, models.md)
9. OpenCode: whether a literal `inherit` is valid in a V2 agent `model` — not
   documented; omission is the documented inherit (checked: agents, models,
   tools pages).
10. Kilo: Task tool parameters (any per-call model/effort) — page not fetched
    (`https://kilo.ai/docs/automate/tools#task-tool`); effort values other than
    the `reasoningEffort` example — not found; `agent/` vs `agents/` directory —
    unverified against the installed CLI.
11. Antigravity: `invoke_subagent` parameters; any effort/thinking level — not
    found (checked: subagents page).
12. zcode: `thoughtLevel` value vocabulary — not enumerated; per-spawn
    override — not documented (checked: subagents page).
13. Gemini CLI: per-spawn model/effort; a thinking level for subagents — not
    found (checked: docs/core/subagents.md).
14. GLM: Flash context window — not fetched; GLM-5.4 API price — not published;
    whether GLM-5.3-FlashX / FlashX-Legal / GLM-5.2 / GLM-5-Turbo are on the
    current plan — unconfirmed; whether GLM-5.3 is weaker than GLM-5.4 — not
    stated in the fetched pages.
15. Prices/contexts not extracted: OpenAI context windows and the GPT-6 Astra /
    GPT-6.1 Terra / GPT-5.3-Codex rows (truncated in my grep); Haiku 5.5 context
    window; all Google API prices (3rd-party snippets only).
16. Not fetched on purpose (economy): Factory Router page, Kilo task-tool page,
    Claude Code env-vars page, omp settings.md, OpenCode migrate-v1 page.
