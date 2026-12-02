# R2 — Validation readiness of kit surfaces

Repo `/Users/lnmtan/Projects/others/SpecDevKit` — `main`, HEAD `66610a0`. Run date 2026-12-02, 09:30–10:05 local.
Repo treated as read-only: no edits, no git writes, `tools/sync.sh` never run from it in any mode. `git status --short` identical before and after (`?? plans/model-effort-matrix.md` only). No `$HOME` use: every run carried `HOME=<temp>` and `KIT_TELEMETRY_DIR=<temp>` where a script could reach a home. No process left running (verified by `ps` after each run). No key, token or base URL read or printed.

Artifacts (all under `/tmp/sdk-model-effort/fix/readiness/`):

| Path | What |
|---|---|
| `validate.sh` | the reusable script (step 6) |
| `gen-head/` | HEAD generator reference tree (`omp/ opencode/ droid/ kilo/ agy/`) |
| `gen-loop.sh` | the first-owner generator loop, standalone |
| `emit-payloads.py` | engine payload driver (design + execute + round-4 + reviewer-diff) |
| `review-asks.py` | spec-review ask producer |
| `ledger-and-ship.py` | mark.py ledger rows + ship `pr-body --json` |
| `work/payloads/` | every emitted payload + `payload-headers.txt` |
| `work/review/` | every ask + systems + `ask-headers.txt` |
| `work/ledger/` | `ledger.jsonl`, `ledger-report.txt`, `ship-pr-body.json` |
| `run1/`, `conc-1/`, `conc-2/` | validate.sh outputs (repo copy, temp home, gen, step logs) |
| `logs/` | raw logs per step (`02-…` … `08-…`) |

---

## 1. Surface table

| # | Surface | Command (from the repo copy unless noted) | Exit | What it proved | Output sample |
|---|---|---|---|---|---|
| 1a | omp / opencode / droid / kilo / agy generators, every archetype | `bash gen-loop.sh /Users/lnmtan/Projects/others/SpecDevKit gen-head` (real repo, `--out` under readiness) | 0 | 15 defs per target; omp 7 manifests; one `.spec-dev-kit-deployed` each for opencode/droid/kilo; agy none | `omp def spec-auditor` · `opencode defs  2 roles -> …/opencode` · `droid defs  2 roles` · `kilo defs  2 roles` · `agy defs  2 roles` |
| 1b | agy = byte copy | `cmp agy/<role>.md skills/<first-owner>/agents/<role>.md` ×15 | 0 (15× same) | agy validates nothing, carries `model:` verbatim | `same analyst.md <- skills/spec-define/agents/analyst.md` |
| 1c | generator reproducibility | `diff -rq gen-head/<t> run1/gen/<t>` ×5 | 0 (5× identical) | the same loop in `validate.sh` reproduces the reference byte-for-byte | `omp: identical … agy: identical` |
| 2a | design payload — architect, tech lens | `python3 skills/spec-design/scripts/graph.py <spec> --emit-spawns --repair tech --wave-dir <dir>` | 0 | non-mutating-to-docs emit works from a copy of the shipped example; writes a `wave` ledger row under `<spec>/runs/` | `# Spawn payload — tech · node tech · wave 4` / `- spec_dir:` `- repo:` `- skill_dir:` / `## Lens: tech (architect → tech-spec.md)` |
| 2b | design payload — analyst, research lens | `… --emit-spawns --repair research` | 0 | same | `# Spawn payload — researcher · node research · wave 4` / `## Lens: research (analyst → tech-spec § Questions & options)` |
| 2c | design payload — tester, qa lens | `… --emit-spawns --repair qa` | 0 | same | `# Spawn payload — qa · node qa · wave 4` |
| 2d | design payload — auditor, contract mode | `… --emit-spawns --repair approve` | 0 | same; the only payload that carries a `Mode:` line | `- Mode: contract — the pre-approve review of the docset (findings only, edit nothing)` / `- Docset fingerprint: 77cc0e8a9619 — …` |
| 2e | execute payload, round 1 | `python3 skills/spec-build/scripts/graph.py <spec> --span execute --emit-spawns --wave-dir <dir>` on spec-build's `copy_fixture` + `set_status approved` | 0 | two implementer payloads (T001, T002); no `Model:` line | `# Spawn payload — implementer · node execute · wave 4` / `- Task entry (verbatim):` |
| 2f | execute payload, round 4 (model step) | same, after writing `(fix 4/5)` on T001 (`test_execute_gates.py:806-825` fixture shape) | 0 | **the round-4 `Model:` line is printable without a run** | `- Model: this round runs one model step above the developer brief's model — fix round 4, the last round that spawns, after rounds 1–3 came back wrong at that model: four rounds spawn, the fifth failure stops` / `- Fix round 4: FAILURE EVIDENCE NOT RECORDED — …/notes/T001.md is absent or empty …` |
| 2g | execute payload, round 4 under `--native-agents` | same + `--native-agents` | 0 | the native form keeps the brief on that round alone | `## Brief — agents/developer.md` present; `NATIVE_MODEL_STEP_NOTE` prepended |
| 2h | `reviewer-diff.md` (tick-commit) | `--span execute --emit-spawns` after `land_all_tasks` | 0 | printable without a run; carries `Mode: implementation-diff` | `# Spawn payload — reviewer · node tick-commit · wave 4` / `- Mode: implementation-diff — the pre-tick implementation review (findings only, edit nothing)` |
| 2i | run ledger, `wave` row | (written by 2e–2h) | — | field order + `model` value today | `{"ts","skill","event":"wave","wave","node","role","lens","stem","payload","input","model":"sonnet","harness":"unknown","prev"}` |
| 3a | spec-review lens ask | `review_orchestrator.py ask --kind review --ctx '{…}'` | 0 | kind is `review`, not `lens`; no header block | first line `The first line of your reply is \`tools: <the tools you actually hold, comma-separated>\`.` … `3. Report only findings from your lens: logic errors.` |
| 3b | triage ask | `ask --kind triage` | 0 | same | `Raw findings from the correctness reviewer for the change under review:` + JSON |
| 3c | confirm ask | `ask --kind confirm` | 0 | same; hunk file written under `<run_dir>/reader-files/` | `You are an independent confirmer. A reviewer reported this finding …` + JSON incl. `"lens": "security"` |
| 3d | fixer / verify / final asks | `ask --kind fixer|verify|final` | 0 each | same | see `work/review/ask-*.md` |
| 3e | fast-mode general | `review_orchestrator.py systems` → `["general"]` | 0 | `general` is a **system** (`{label,name,system,focus}`), not an ask kind; the fast-mode ask is `review` with `lens.focus` set to the general focus | `You are the sole reviewer on a small change. You combine three lenses — correctness …, security …, and quality …` (550 chars) |
| 3f | batch | `ask --kind batch --ctx '{"batch":[…]}'` | 0 | one probe renders a wave | `batch -> 2 asks, lengths 594, 1856` |
| 4a | spec-ship integrator payload (pr-text) | **no builder**; inputs = `python3 skills/spec-ship/scripts/ship.py pr-body demo --base main --json` | 0 | the "payload" is prose in `contracts/run.md:122-127`; the script produces its data object only | keys `base, body, branch, changes, create, delivered, dependencies, docs_impact, head, parked, proof, requirements, review, rollout, spec, spec_path, tier, title, type, what, why` |
| 4b | spec-ship integrator payload (threads) | **no builder**; input = `ship.py comments <name> --json` | not run (needs a PR) | contract prose only (`contracts/run.md:126-127`) | — |
| 4c | spec-release release-manager payload | **no builder, no print path** | — | prose in `spec-release/contracts/run.md:124-127`; `release.py` has `collect/notes/...` only | — |
| 4d | spec-discover panelist payload | **no builder, no print path** | — | prose in `spec-discover/SKILL.md:201-230` (§ Spawn mechanics) + `contracts/run.md` | — |
| 4e | spec-discover stage-2a researcher ask | **no builder, no brief** | — | `SKILL.md:96-98` names a brief-less spawn; A5 Change 3 proposes the brief | — |
| 5 | mark.py ledger, claim → land | `ledger-and-ship.py` (= `test_mark.py::RunLedgerTests` staging: `hand_fixture` → `make_wave` → `claim --wave --run-id r-ab12 --harness claude-code` → `digest_file` → `land T001`) | 0 / 0 | three rows written; field order per event recorded (§ 3) | `claimed 1: T001` / `landed T001 (implemented)` |
| 6 | validate.sh | `bash validate.sh /Users/lnmtan/Projects/others/SpecDevKit` | **0** | 10/10 steps PASS from a fresh process, 80 s wall | `SUMMARY  PASS=10 FAIL=0` |

Notes on the surfaces:
- `graph.py` has **no subcommands** — `emit`/`plan`/`print` are not verbs. The non-mutating path is `--emit-spawns` (+ `--repair NODE` for single roles, `--wave-dir DIR` to keep files out of the spec dir). It writes no doc file, but it **does append `wave` rows to `<spec>/runs/ledger.jsonl`**, so run it on a copy of the spec dir.
- `--run --dry-run` exists ("print the full wave plan and execute nothing — payload files are still written") but was not needed; `--emit-spawns` already prints the plan lines.
- `KIT_TELEMETRY_DIR` relocates the telemetry store (`telemetry.py:17-18, 41`); set it wherever `graph.py`/`mark.py` run or they write under the real home.

---

## 2. HEAD generator reference (`gen-head/`)

Counts: `omp` 15 `.md` + 7 `.spec-dev-kit-omp-defs-<skill>` manifests · `opencode` 15 `.md` + `.spec-dev-kit-deployed` · `droid` 15 + ledger · `kilo` 15 + ledger · `agy` 15, no ledger. First owners under sync.sh's glob order: `auditor.md` → spec-build, `analyst.md` → spec-define, every other archetype → its only skill.

Frontmatter lines matching `model:` / `thinking-level:` / `reasoningEffort` / `effort` / `reasoning`:

| Brief (source `model:`) | omp | opencode | droid | kilo | agy |
|---|---|---|---|---|---|
| analyst (`sonnet`, `spec-define/agents/analyst.md:13`) | `model: "@smol"` (:4) | — | `model: inherit` (:4) | — | `model: sonnet` (:13) |
| developer (`sonnet`, `spec-build/agents/developer.md:10`) | `model: "@smol"` (:4) | — | `model: inherit` (:4) | — | `model: sonnet` (:10) |
| architect, tester, auditor, panelist, integrator, release-manager, spec-review-{scout,correctness,security,quality,confirmer,verifier,fixer} (`inherit`) | — | — | `model: inherit` (:4) | — | `model: inherit` (as written) |

- `thinking-level:`, `reasoningEffort`, `effort`, `reasoning`: **zero hits in any target** — no brief carries `effort:` at HEAD (A1 § 0).
- omp: `tools: read, grep, glob, bash, write, edit, web_search` (lower-cased); only the two `sonnet` briefs get a `model:` line.
- droid: every def gets `model: inherit`; `tools: ["Read", "Grep", …]`.
- opencode/kilo: `description`, `mode: subagent`, `permission:` map — never a model line.
- agy: byte copy of the first-owner brief, frontmatter included.
- Manifests: `.spec-dev-kit-omp-defs-<skill>` = one `<sha256> <role>.md` line per role (2/1/2/1/1/7/1 = 15).

---

## 3. Payload header lines per skill (today)

**spec-design / spec-build `graph.py` (`build_payload`, `graph.py:1686-1795`)** — header block = title line + `- spec_dir:` + `- repo:` [+ isolated-worktree line] + `- skill_dir:` [+ `- Model:` on round 4 only]. Then `TOOLS_ASK`, `## Input payload`, `## Brief`, lens sections, shared protocol, digest file.

| Payload | `Role:` | `Lens:` | `Mode:` | `Model:` | `Effort:` | spec/task pointers |
|---|---|---|---|---|---|---|
| tech.md | none (title `tech · node tech`) | `## Lens: tech (architect → tech-spec.md)` as a carried section | — | — | — | `- spec_dir:` `- repo:` `- skill_dir:`; input repeats `- spec_dir:` (with the research-record pointer) and `- repo root:` and `- Work type:` |
| researcher.md | none | `## Lens: research (analyst → tech-spec § Questions & options)` | — | — | — | `- spec_dir:` |
| qa.md | none | `## Lens: qa` (tester) | — | — | — | `- spec_dir:` `- Work type:` |
| reviewer-contract.md | none (title `reviewer · node approve`) | — (auditor is lensless) | `- Mode: contract — the pre-approve review of the docset (findings only, edit nothing)` | — | — | `- spec_dir:` `- Docset fingerprint: <12hex> — …freeze.py --approve --review…` `- Work type:` + requirement list |
| implementer-T00n.md round 1 | none (title `implementer · node execute`) | — (developer lensless) | — | **absent** | — | `- Task entry (verbatim):` `- spec_dir:` `- Work type:`; brief body states "Rounds 1–3 run on your brief's model; round 4 goes to a fresh developer one model step up (its payload's `Model:` line says …)" |
| implementer-T001.md round 4 | none | — | — | **`- Model: this round runs one model step above the developer brief's model — fix round 4, the last round that spawns, after rounds 1–3 came back wrong at that model: four rounds spawn, the fifth failure stops`** | — | + `- Fix round 4: FAILURE EVIDENCE NOT RECORDED — <notes/T001.md> …`; emit line: `— fix round 4: runs one model step above the developer brief's model` |
| reviewer-diff.md | none (title `reviewer · node tick-commit`) | — | `- Mode: implementation-diff — the pre-tick implementation review (findings only, edit nothing)` | — | — | `- spec_dir:` |

No payload anywhere carries a literal `Role:` or `Effort:` line; the role is in the title and the lens in a `## Lens:` section. `{model}` for the runner template = brief model (`sonnet` for developer) and `sonnet+1` on round 4 (`payload_model`, `graph.py:1582-1586`); `substitute()` (`:2009`) has no `{effort}`.

Run ledger `wave` row (written by every emit): `ts, skill, event, wave, node, role, lens, stem, payload, input, model, harness, prev` — `model` is the **brief's** model (`sonnet`), not `sonnet+1`, even on the round-4 emit.

**spec-review `review_orchestrator.py`** — an ask is `TOOLS_ASK + renderer(ctx)` (`:2334`). Kinds: `scout, review, review-project, triage, triage-project, cross-lens, confirm, confirm-project, final, final-project, fixer, verify, fix-review, loop-final` (`ASK_RENDERERS`, `:2311-2317`). `batch` is a ctx shape, `general` a system.

| Ask | `Role:` | `Lens:` | `Mode:` | `Model:` | `Effort:` | Pointers |
|---|---|---|---|---|---|---|
| review (the lens ask) | none | prose: `Report only findings from your lens: <lens.focus>` | none | none | none | diff file `…/reader-files/diff.patch`, repo root, scout map, intent |
| triage | `You are the triage editor.` (prose) | `Raw findings from the <lens_label> reviewer` | none | none | none | findings JSON, intent |
| confirm | `You are an independent confirmer.` | `"lens"` inside the finding JSON only | none | none | none | hunk file path, finding JSON |
| fixer | prose `Fix the confirmed findings on the change (\`git diff HEAD\`)` | `"lens"` in JSON | none | none | none | repo root, unresolved JSON |
| verify | prose | `"lens"` in JSON | none | none | none | finding JSON, notes |
| general (fast mode) | system: `You are the sole reviewer on a small change.` | three lenses in one sentence | none | none | none | — |

**spec-ship / spec-release / spec-discover** — no builder code; the payload contract is prose:
- integrator (`spec-ship/contracts/run.md:122-127`): `1. \`Mode: pr-text\` or \`Mode: threads\`. 2. The absolute path of protocol/ship-protocol.md … 3. The repo root and the spec dir, absolute. 4. The mode's data … pr-text — the pr-body --json object; threads — the comments --json object.` This is the one skill whose payload contract names a `Mode:` line — written by the session, not code.
- release-manager (`spec-release/contracts/run.md:124-127`): "Payload: the collect JSON, the drafted section, the version and tag, one prior changelog section for voice, and the absolute path of `protocol/release-protocol.md`."
- panelist (`spec-discover/SKILL.md:201-220`): problem restatement + `<skill_dir>/protocol/lenses.md` path + lens name + `<skill_dir>/protocol/panel-protocol.md` path + evidence pack.
- stage-2a researcher (`spec-discover/SKILL.md:96-98`): brief-less; the session improvises the prompt.

Tests that exercise these handoffs instead of a builder: `spec-ship/tests/test_ship.py::test_pr_body_renders_every_contract_section` (`:395`), `::test_pr_body_renders_the_tiny_fallbacks` (`:444`), `test_digests.py` (`pr-text`/`threads` grammar), `test_ship_rulings.py::test_a_recorded_ruling_reaches_its_thread_and_the_payload` (`:77`); `spec-release/tests/test_digests.py` (release-manager grammar + `--require-tools`); `spec-discover/tests/test_flow_contracts.py::test_run_contract_arbitrates_digest_grammar_and_payload` (`:106`), `::test_panelist_brief_is_def_generator_compatible` (`:87`).

---

## 4. Ledger row (today)

From `work/ledger/ledger.jsonl` (claim → digest sweep → land), field order exactly as written:

```
claim:  ts, skill, event, run, wave, task, role, lens, stem, payload, model, harness, prev
digest: ts, skill, event, wave, task, role, stem, harness, digest, outcome, tools-reported, prev
land:   ts, skill, event, run, wave, task, role, stem, digest, outcome, prev
```

```
{"ts": "2026-12-02T02:42:25.838250+00:00", "skill": "spec-build", "event": "claim", "run": "r-ab12", "wave": 4, "task": "T001", "role": "implementer", "lens": "build", "stem": "implementer-T001", "payload": "d4e4877bac97", "model": "sonnet", "harness": "claude-code", "prev": null}
```

`model` appears on `claim` and `wave` rows only (`specstate.LEDGER_FIELDS`, `specstate.py:650-652`; an unknown field raises `KeyError` at `:800-802` — A1 C.11). There is no `effort` field; no ledger header line — the file is headerless JSONL, one object per row. `--harness` is claim's flag alone (`land --harness` → exit 2).

---

## 5. The script

`/tmp/sdk-model-effort/fix/readiness/validate.sh` — `bash validate.sh <repo-path>`; `VALIDATE_OUT=<dir>` overrides the output dir (default `mktemp -d $TMPDIR/sdk-validate.XXXXXX`).

Steps: (a) `rsync -a --exclude .git --exclude __pycache__` into `<out>/repo` — no `git init`: no check in (d) needs git (`drift-check.py` regenerates agy into a `TemporaryDirectory` and byte-compares; `check.py` on mini-spec passes without git — its `cat-file` probes degrade); (b) writes `<out>/gen-loop.sh` (bash-3.2 safe) and runs it into `<out>/gen/`; (c) `HOME=<out>/home` with `.config/opencode`, `.factory`, `.config/kilo` pre-created → `tools/sync.sh` then `--check`, then a `diff -rq` of source repo vs copy (install must leave the copy byte-identical); (d) the six read-only checks; (e) `SUMMARY  PASS=n FAIL=m`, exit 1 on any FAIL. Each step's full output lands in `<out>/step-<name>.log`.

Run 1 (alone, 09:44:03–09:45:22): **exit 0, 10/10 PASS, 80 s wall**, `time -l` 15.9 u / 25.2 s sys, 38 MB max RSS. Step split by log mtimes: gen-loop ≈ 1 s, sync-install ≈ 59 s, sync-check ≈ 16 s, the six checks ≈ 3 s total. `--check` verdicts: 160 `OK`, 0 MISSING/DRIFT/STALE. Temp home: 2,069 files (vs 1,517 with a bare HOME — the optional roots add the opencode/droid/kilo defs, commands and skills). `droid defs`/`kilo defs`/`opencode defs` each fired 14× (the 15th archetype per dialect is the `skip … shared archetype, byte-identical` dedup), `agy` 7×, `omp` 44×.

Known limits:
- `sync-install` wall time is load-sensitive: 54 s / 61 s / 89 s for the same work on a machine drifting from load 3.6 to 7 (spawn-bound: `shasum`/`cp`/python per file). R1's 35 s was a bare HOME on a quiet box. Budget 60–90 s, not 35.
- The script does not run the test suites (by design — R1 timed them) and does not exercise the payload/ask surfaces of § 1 rows 2–5; those are the three drivers beside it.
- `rsync` without `.git` means any future check that shells to `git` in the repo copy would see "not a git repo"; add `git init && git add -A && git commit` to step (a) only if that happens.
- Bash 3.2: A1's `declare -A` recipe fails (`declare: -A: invalid option`); the shipped loop uses space-separated name/file lists instead.
- The `post-install-drift` diff excludes `spawns` and `.git`; `check.py` on the copied mini-spec runs git probes that fail softly (0 fail, 0 warn).

---

## 6. Resources and concurrency

| Measure | Before | After |
|---|---|---|
| `uptime` load (1/5/15 min) | 3.69 / 8.27 / 11.60 (09:44) | 5.32 / 7.63 / 11.02 (09:45) |
| `vm_stat` pages free (16 KiB pages) | 5,240 (~0.08 GB) | 167,485 (~2.6 GB) |
| pages active | 334,726 | 267,810 |
| pages inactive | 333,406 | 264,428 |
| pages wired | 164,019 | 207,469 |
| compressor occupied | 693,998 (~10.7 GB) | 621,622 (~9.6 GB) |
| swapouts (lifetime) | 67,644 | 67,644 (no new swap) |

Memory moved toward *less* pressure during the run (other sessions freed; the validator itself peaks at 38 MB RSS per process). Machine is memory-tight (compressor ~10 GB) but the validator is not the consumer.

- **Wall time:** `validate.sh` 80 s alone; **74 s and 74 s for two concurrent runs** (`conc-1`, `conc-2`, both 10/10 PASS) — no measurable contention between two validators on 12 CPUs.
- **Processes at peak:** 7 matched processes for one validator during the sync step (sample every 0.5 s over 144 samples; mode 4). 14 for two validators. The sync step is a chain of short-lived `shasum`/`cmp`/python processes, never a pool.
- **Per-step `time -l` (sequential, load ~4):** sync-install 54–89 s real, 34 MB; sync-check 16 s, 24 MB; drift-check 0.8 s, 37 MB; gen-loop 1.5 s, 22 MB.
- **Recommendation (12 CPUs / 24 GB):** **4 concurrent `validate.sh`** is safe (≈28 peak processes, < 200 MB RSS total, each 75–90 s); the ceiling is the shared `$TMPDIR` spawn throughput, not CPU or RAM. Do **not** co-schedule validators with `tools/tests/run.sh` — that suite's `test_sync.py` spawns a 12-worker `multiprocessing` pool (R1 § 6) and each worker runs the same `sync.sh`; pair validators with the single-process skill suites instead. For the mission's full gate (suites + `validate.sh`), stay at **2 validators**, as R1 advised.

Disk: one `validate.sh` run leaves ~27 MB under `<out>` (repo copy 638 files + temp home 2,069 files); `gen-head/` 612 KB; `work/` 9.9 MB. All safe to delete.

---

## 7. Blockers

None for the surfaces. Every validator surface is reachable from a fresh process without a model run, without `$HOME`, and without writing the real repo.

One environmental note carried from R1: `land` on the shipped mini-spec fixture refuses (exit 1) because its TCs run `python3 -m pytest` and pytest is absent on this machine; `test_mark.py`'s `hand_fixture` (one-liner proof) is the staging that lands — used here.

---

## 8. Surprises

1. **`graph.py --emit-spawns` is not read-only**: it appends `wave` rows to `<spec>/runs/ledger.jsonl` (`write_wave_payloads` → `specstate.ledger_event`, `graph.py:1985`). "Non-mutating" is true of the docset only; run it on a copy. `--repair NODE` is the way to print a single design role in or out of the frontier — there are no `emit`/`plan`/`print` subcommands.
2. **The round-4 `Model:` line is printable without a run** — one regex edit of `task.md` (`(fix 4/5)` on T001) plus `--emit-spawns`. The round-4 *ledger* `wave` row still says `"model": "sonnet"`; `+1` reaches only `{model}` in the runner template. A ledger `effort`/model-step field has to be added deliberately (`LEDGER_FIELDS` raises `KeyError` on unknown keys).
3. **spec-review has no `lens` or `general` ask kind.** The lens ask is `review`; `general` is a *system* (`systems` → `general.system`), and `batch` is a ctx shape (`{"batch":[…]}`) rendered by one probe. No ask carries any `Role:`/`Lens:`/`Mode:`/`Model:`/`Effort:` header — the lens rides prose (`Report only findings from your lens: …`).
4. **spec-ship, spec-release and spec-discover have no payload builder at all.** The integrator/release-manager/panelist payloads are prose contracts the session composes; the only code produces the *data* the payload carries (`ship.py pr-body --json`). A mission expecting to add `Model:`/`Effort:` lines "in the builder" for these three has nothing to hook — it is a doc change plus a contract-test change.
5. **The integrator payload contract already names a `Mode:` line** (`spec-ship/contracts/run.md:122`) — the one place outside `graph.py` where a header-style line is prescribed, and it is hand-written by the session.
6. **A1's generator recipe uses `declare -A`, which macOS bash 3.2 rejects.** The loop had to be rewritten with positional lists; both `gen-loop.sh` and `validate.sh` carry the 3.2-safe form.
7. **Pre-creating the optional harness roots roughly doubles `sync.sh` install time** (1,517 → 2,069 files; ~35 s bare vs 54–89 s with opencode/droid/kilo active). The faithful exercise is the slower one.
8. **`sync.sh` install is spawn-bound and load-sensitive**: the identical install measured 54, 61 and 89 s within ten minutes on the same machine. Any budget for validators should quote a range.
9. **Kilo's defs land in `~/.config/kilo/agent/`** (singular), beside `command/` and `skills/`.
10. **My own two-validator sampler, not the validators, caused a 15-minute timeout** (a nested background loop whose `kill` targeted the wrong pid); both validators finished in 74 s. Noted because the ps-sampling recipe is easy to get wrong: start the sampler with a single loop and a done-file, and `wait` on it explicitly.
