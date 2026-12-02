# R1 — Dependency readiness and baseline suites

Repo: /Users/lnmtan/Projects/others/SpecDevKit — branch `main`, HEAD `66610a0`.
Run date: 2026-12-02, 09:15–09:28 local. Everything below was executed on this machine in that window.
Logs: `/tmp/sdk-model-effort/fix/readiness/logs/` (one file per suite, raw, including the `/usr/bin/time -l` block).
Repo was treated as read-only: no edits, no git writes, no install-mode `sync.sh` against the real `$HOME`.

---

## 1. Dependencies

| Tool | Version / path | Status |
|---|---|---|
| python3 | 3.15.2 | available (runners require >= 3.10) |
| git | 2.54.0 (Apple Git-157) | available |
| droid | 1.24.0, /Users/lnmtan/.local/bin/droid | available |
| GNU bash (runs `run.sh`, `sync.sh`) | 3.2.57(1)-release arm64 | available — scripts carry explicit bash-3.2 guards (`${arr[@]+"${arr[@]}"}`) |
| /usr/bin/time (BSD, `-l`) | macOS stock | available (`real`, `maximum resident set size`) |
| shasum / awk / sed / diff / cmp / find / xargs | /usr/bin | available |
| uvx / uv | /Users/lnmtan/.local/bin/ | available (only the `run.sh` fallback; not used, python3 is new enough) |
| node / gh | /opt/homebrew/bin | available (not needed by any suite) |
| pytest | absent | not needed — every suite is stdlib `unittest`; its absence flips four `spec-review/tests/test_gate.py` cases onto the uv-detection branch (uv present), all pass |
| Harnesses with an install root on this machine | homes present: `~/.agents`, `~/.claude`, `~/.zcode`, `~/.omp`, `~/.config/opencode`, `~/.config/kilo`, `~/.factory`, `~/.gemini`; CLIs: `claude`, `opencode`, `agy` on PATH; `omp`, `zcode`, `kilo` not on PATH | informational — this is what makes `sync.sh` treat the opencode/droid/kilo roots as active here |

Blocked: nothing. Secrets: no config file was opened; no key, token or base URL was read or printed.

---

## 2. Baseline suites (all at HEAD, run sequentially, one after another)

Command form for the skill suites: `bash skills/<name>/tests/run.sh` (shebang `#!/usr/bin/env bash`; AGENTS.md's form).
Tooling suite: `bash tools/tests/run.sh` — it has the same shebang and a `cd` to its own tool dir, and AGENTS.md gives no other form.

| # | Command | Exit | Files | Tests | OK / FAILED | Wall (s) | Max RSS (MB) |
|---|---|---|---|---|---|---|---|
| 1 | `bash skills/spec-discover/tests/run.sh` | 0 | 3 | 31 | 3 / 0 | 4.10 | 23.5 |
| 2 | `bash skills/spec-define/tests/run.sh` | 0 | 2 | 10 | 2 / 0 | 2.71 | 33.6 |
| 3 | `bash skills/spec-design/tests/run.sh` | 0 | 7 | 448 | 7 / 0 | 93.64 | 45.8 |
| 4 | `bash skills/spec-build/tests/run.sh` | 0 | 15 | 249 | 15 / 0 | 155.67 | 39.4 |
| 5 | `bash skills/spec-review/tests/run.sh` | 0 | 3 | 100 | 3 / 0 | 43.16 | 32.6 |
| 6 | `bash skills/spec-ship/tests/run.sh` | 0 | 4 | 56 | 4 / 0 | 42.96 | 26.9 |
| 7 | `bash skills/spec-release/tests/run.sh` | 0 | 2 | 48 | 2 / 0 | 40.59 | 31.1 |
| 8 | `bash tools/tests/run.sh` | 0 | 19 | 242 | 19 / 0 | 147.97 | 38.8 |
| 9 | `python3 tools/drift-check.py` | 0 | — | — | final line `OK  34 cases across 7 skills, 30 recorded results, all citing real cases` | 0.69 | 32.1 |
| 10 | `python3 skills/spec-design/scripts/check.py skills/spec-design/examples/mini-spec/specs/mini-spec` | 0 | — | — | green | 0.07 | 28.6 |

Totals: **1,184 unittest tests (942 skill + 242 tooling), 0 failures, 0 skips** (every "OK" line is the bare `OK`; the word "skipped" in the logs is only inside test names and omp-defs notes).
Gate wall time: 531.6 s = **8 min 52 s** sequential (epoch 1796177802 → 1796178334; sum of per-suite wall equals the span, so there was no idle gap).
RSS figures are the `maximum resident set size` of the `time`'d process tree's largest member as reported by `-l`; the parallel tooling suite's number is per-process, not the sum.

Per-test-file counts (`== <file>` → `Ran N test(s)`, from the logs; use `^Ran [0-9]+ tests? in` when recounting — four files print the singular `Ran 1 test`):
- spec-discover: test_digests 6, test_flow_contracts 11, test_handoff_check 14
- spec-define: test_digests 4, test_intent_flow 6
- spec-design: test_check 103, test_digests 21, test_graph 183, test_run_budgets 25, test_span_gates 13, test_specstate 92, test_worktrees 11
- spec-build: test_audit_scope 2, test_base_fairness 27, test_claim_registry 18, test_delivery_block_shipped 3, test_delivery_pass 10, test_digests 5, test_env_blocked_proofs 30, test_execute_gates 46, test_mark 54, test_migrate 1, test_pending_proofs 17, test_redeliver 2, test_run_budgets 10, test_verifiers 11, test_worktrees 13
- spec-review: test_gate 25, test_review_orchestrator 64, test_stop_ask 11
- spec-ship: test_digests 7, test_ship 37, test_ship_proof_rulings 6, test_ship_rulings 6
- spec-release: test_digests 6, test_release 42
- tools: test_agent_defs 25, test_chain 1, test_ci_triage 3, test_dogfood 2, test_drift_check 16, test_evals 23, test_grade 11, test_handshake_names 1, test_hooks 31, test_kit_rules 10, test_manifests 6, test_omp_defs 18, test_ownership 32, test_parity 8, test_refs 2, test_release 6, test_review_handshake 1, test_sync 39 (114.9 s — the long pole of the tooling suite), test_telemetry 7

### grade.py mechanical baseline (non-mutating mode)

`python3 tools/grade.py --skip-suites --skip-sync --out /tmp/sdk-model-effort/fix/readiness/grade-baseline.md` — exit 0, 1.06 s, RSS 32.6 MB. Report saved at `/tmp/sdk-model-effort/fix/readiness/grade-baseline.md`.
Score lines (mechanical /10): skill:spec-build 6.89 · spec-define 7.11 · spec-design 6.89 · spec-discover 8.0 · spec-release 5.11 · spec-review 7.48 · spec-ship 2.44; agents all 10.0 except release-manager 7.82. Repo context: `drift-check: PASS`, `sync --check: 0 stale deployed file(s)`.

---

## 3. Tool CLIs

| Tool | Invocation result | Flags accepted | Root / output override |
|---|---|---|---|
| `tools/evals.py` | `list` → exit 0, `34 case(s)` across 7 skills (fresh / unstamped / none) | subcommands `list`, `run <selector> [--overwrite]`, `validate <selector> [transcript] [--contract-bent X] [--repo .] [--overwrite]`, `procedure <selector>`, `report` | `--repo` (validate only, default `.`) |
| `tools/grade.py` | `--help` → exit 0 | `--skip-suites`, `--skip-sync`, `--json`, `--out FILE` | `--out` = report path only. **Default mode runs `drift-check.py` and `bash tools/sync.sh --check` (120 s timeout) against the real `$HOME`**; without `--skip-suites` it also runs all seven skill suites. Non-mutating in every mode (reads, writes only `--out`) |
| `tools/agent-defs.py` | `--help` → `unknown arg: --help`, exit 1 (hand-rolled parser, no help flag) | `--target {opencode\|droid\|kilo\|agy}` (required), `--skill-dir <dir>` (required), `--out <dir>` (required), `--only a.md,b.md` | **No default root — `--out` is always explicit**, so the caller picks the destination; `sync.sh` passes `$HOME`-derived roots |
| `tools/omp-defs.py` | `--help` → usage line, exit 1 | `--skill-dir <dir>`, `--out <dir>`, `--only a.md,b.md` | same — `--out` explicit, no HOME default inside the tool |
| `tools/plugin-manifest.py` | `--help` → exit 0 | `--check` | none: writes the committed `marketplace.json` / `plugin.json` in the repo (ROOT from `__file__`) — plain mode is a repo write, `--check` is read-only |
| `tools/kit-rules.py` | `--help` → exit 0 | `--check` | none: ROOT from `__file__`; plain mode rewrites the two carrier briefs in the repo, `--check` is read-only |
| `tools/drift-check.py` (extra) | `--help` → exit 0 | none | read-only, ROOT from `__file__` |
| `tools/hooks.py` (extra, called by sync) | not run standalone | `--target {claude\|zcode}` `--freeze <abs path>` `--out <dir>` `[--check \| --stage <dir>]` | `--out` explicit |

Takeaway for the mission: only `grade.py` (default mode) and `sync.sh` reach into `$HOME`; the three generators take `--out` and can be driven against a scratch directory directly.

---

## 4. `tools/sync.sh` semantics

1,397 lines; read in full (`/Users/lnmtan/Projects/others/SpecDevKit/tools/sync.sh`).

### Environment and flags

- **The only environment variable it honours is `HOME`** (plus `PATH` implicitly, and `TMPDIR` through `mktemp`). There is no target/skill selection flag: every `skills/*/` with a `SKILL.md` is synced. There is no `--out`/root override.
- Flags (lines 139–152): `usage: tools/sync.sh [--dry-run|--check]`, `--dry-run) DRY_RUN=1 ;;`, `--check) CHECK=1 ;;`; unknown argument → exit 2; `--dry-run and --check are mutually exclusive` → exit 2. Plain = install.
- `PKG_ROOT` is derived from the script's own location (line 135), so the repo it installs from is wherever the script lives.
- Roots, all under `$HOME` (lines 158–177):
  ```
  CLAUDE_SKILLS_ROOT="$HOME/.claude/skills"
    "$HOME/.agents/skills"
    "$HOME/.omp/agent/skills"
  COMMANDS_ROOTS=(
    "$HOME/.agents/commands"
    "$HOME/.claude/commands"
    "$HOME/.zcode/commands"
  OPENCODE_AGENTS_ROOT="$HOME/.config/opencode/agents"
  DROID_AGENTS_ROOT="$HOME/.factory/droids"
  DROID_COMMANDS_ROOT="$HOME/.factory/commands"
  KILO_HOME="$HOME/.config/kilo"
  KILO_COMMANDS_ROOT="$KILO_HOME/command"
  ```
  Unconditional: `.agents/skills`, `.claude/skills`, `.omp/agent/skills`, the three command roots, `.claude/agents`, `.omp/agent/agents`, `.claude/spec-dev-kit`, `.zcode/spec-dev-kit`. Gated on the harness home existing: opencode, droid (`.factory`), kilo. `.gemini` is never written (agy consumes the repo as a plugin).
- Scratch outside HOME, always: `VIEW_STAGE="$(mktemp -d)"` (695), `DEF_OWNERS="$(mktemp)"` (720), `preflight_stage="$(mktemp -d)"` (788), plus `hooks.py`/`agent-defs.py`/`omp-defs.py` stage dirs; all removed — `trap 'rm -rf "$preflight_stage" "$DEF_OWNERS" "$VIEW_STAGE"' EXIT` (721) and the `finally: shutil.rmtree(stage)` in each generator.

### What each mode does

Common to all modes: snapshot claimed names → `build_views` (skills minus `tests/`, claude view also minus `.claude-plugin`/`commands`) → preflight: one planner process `python3 "$PKG_ROOT/tools/ownership.py" serve` (801) classifies every destination create/update/unchanged/delete/refuse from the `.spec-dev-kit-deployed` ledger; every generator output is rendered to scratch first; `PREFLIGHT FAILED — nothing was written` exits 1 on any refusal. Then retired-skills sweep, stale defs and stale guards, each branching on `DRY_RUN`/`CHECK`.

- `--dry-run`: prints `plan  <decision> <dest>` per destination, then `dry run complete — nothing was written, no ownership recorded` (1027) and exits. Writes nothing anywhere (observed: HOME stayed empty).
- `--check`: skips the apply block — `# --check stops here: the preflight above reported refusals and the verify pass below reports drift — read-only either way` (1032), guarded by `if [ "$CHECK" = 0 ]; then` (1034) — then the **verify pass**: per skill, VERSION == SKILL.md `version:`; description <= 1024 chars; `verify_tree` sha256-compares each installed tree to the view; `verify_command` per command per root; `cmp` each brief against `~/.claude/agents/<name>`; regenerate omp defs / opencode / droid / kilo defs / agy personas into `mktemp -d` and `cmp` (removed after: `rm -rf "$t2"`, `rm -rf "$t3"`, `rm -rf "$tmp"`); `python3 "$PKG_ROOT/tools/hooks.py" --check --target "$tgt"` (1372) whose `report()` docstring is "byte-compare an installed root against the staging render, writing nothing"; `check_stale_commands`; `python3 "$PKG_ROOT/tools/kit-rules.py" --check || fail=1` (1388). Exit = `$fail`. Header line 132: `Neither mode writes a destination or records ownership.`
- Install (plain): inside the `CHECK = 0` block it first **writes into the repo** — `python3 "$PKG_ROOT/tools/kit-rules.py"` (1041) rewrites the two carrier briefs, `python3 "$PKG_ROOT/tools/parity.py"` (1048) rewrites the replica scripts, and `tools/agent-defs.py --target agy ... --out "$PKG_ROOT/agents"` (1189) rewrites the committed personas — then installs to the HOME roots with per-file atomic puts and ledger rewrites. It never writes `settings.json` / `config.json`; guard registration stays a manual paste.

**So: `--check` writes nothing under `$HOME`** (scratch only in `$TMPDIR`, removed). **Install mode writes to `$HOME` and to the repo tree**, which is why it must not be run in the real repo either.

### Temp-HOME exercise

Because install mode writes into the repo, I ran it from a **copy** of the repo (`rsync -a --exclude .git --exclude __pycache__` → `/tmp/sdk-model-effort/fix/readiness/repo-copy/`) with `HOME=$(mktemp -d)` (`/var/folders/50/64x_m34n14sdf2lmdd_c6v3m0000gp/T/tmp.0jJwen5BEL`, recorded in `logs/sync-temp-home.path`). This is a faithful exercise: the real repo's own `tools/tests/test_sync.py` uses the identical pattern (line 134: `env=dict(os.environ, HOME=str(self.home))`).

1. `--dry-run`: exit 0, 1,486 `plan` lines, HOME still empty afterwards.
2. Install: exit 0, **35.26 s wall, 33.6 MB RSS**, 1,517 files created in the temp HOME. With a fresh HOME the optional roots are skipped loudly (`skip  droid commands — ~/.factory absent (harness not installed)`, same for kilo skills/commands/defs and opencode defs) — so a bare temp HOME exercises the unconditional roots only; to exercise the opencode/droid/kilo roots, `mkdir -p $HOME/.config/opencode $HOME/.factory $HOME/.config/kilo` before running. Ends with the two `recommended: register the approval guard — paste .../REGISTER.md into ...` lines.
   The repo-copy was byte-identical to the real repo after install (`diff -rq` empty) — the kit-rules, parity and agy regenerations are no-ops at HEAD.
3. Files created (tree, `find -maxdepth 4`, first 40 lines):
   ```
   ./.agents
   ./.agents/commands
   ./.agents/commands/.spec-dev-kit-deployed
   ./.agents/commands/spec-build.md
   ./.agents/commands/spec-define.md
   ./.agents/commands/spec-design.md
   ./.agents/commands/spec-discover.md
   ./.agents/commands/spec-release.md
   ./.agents/commands/spec-review.md
   ./.agents/commands/spec-ship.md
   ./.agents/skills
   ./.agents/skills/spec-build
   ./.agents/skills/spec-define
   ./.agents/skills/spec-design
   ./.agents/skills/spec-discover
   ./.agents/skills/spec-release
   ./.agents/skills/spec-review
   ./.agents/skills/spec-ship
   ./.claude
   ./.claude/agents
   ./.claude/agents/.spec-dev-kit-deployed
   ./.claude/agents/analyst.md
   ./.claude/agents/architect.md
   ./.claude/agents/auditor.md
   ./.claude/agents/developer.md
   ./.claude/agents/integrator.md
   ./.claude/agents/panelist.md
   ./.claude/agents/release-manager.md
   ./.claude/agents/spec-review-confirmer.md
   ./.claude/agents/spec-review-correctness.md
   ./.claude/agents/spec-review-fixer.md
   ./.claude/agents/spec-review-quality.md
   ./.claude/agents/spec-review-scout.md
   ./.claude/agents/spec-review-security.md
   ./.claude/agents/spec-review-verifier.md
   ./.claude/agents/tester.md
   ./.claude/commands
   ./.claude/commands/.spec-dev-kit-deployed
   ./.claude/commands/spec-build.md
   ```
   (beyond the cut: `.claude/skills/spec-*`, `.claude/spec-dev-kit/{spec-kit-guard.py,REGISTER.md,.spec-dev-kit-deployed}`, `.zcode/commands/*`, `.zcode/spec-dev-kit/*`, `.omp/agent/skills/spec-*`, `.omp/agent/agents/*` + `.spec-dev-kit-omp-defs-<skill>` manifests; 27 ledger files in total).
4. `--check` in that temp HOME: exit 0, **8.81 s, 24.0 MB RSS**, 102 verdict lines, all `OK`, 0 MISSING/DRIFT/STALE/REFUSE; file count in the temp HOME unchanged at 1,517; no `hooks-stage-*` / `agent-defs-stage-*` left in `$TMPDIR`; no leftover `ownership.py serve` process.

### `--check` against the real `$HOME` (source proven read-only first)

`bash tools/sync.sh --check` → **exit 1**, 17.33 s, 24.4 MB RSS, 145 `OK` lines and 8 `MISSING` lines, no DRIFT/STALE/REFUSE:
```
MISSING ~/.factory/commands/spec-build.md     (printed twice)
MISSING ~/.factory/commands/spec-define.md
MISSING ~/.factory/commands/spec-design.md
MISSING ~/.factory/commands/spec-discover.md
MISSING ~/.factory/commands/spec-release.md
MISSING ~/.factory/commands/spec-review.md
MISSING ~/.factory/commands/spec-ship.md
```
Cause: `~/.factory` exists on this machine, so the Droid command root is active for verify, but `~/.factory/commands/` does not exist — sync has not been run in install mode since that root was added. This is local install state, not a HEAD defect (the temp-HOME install + check above is clean). It means **the real-HOME `--check` is not a usable "expected clean" baseline until the owner runs `bash tools/sync.sh` once**. Every other surface on the real HOME (skills trees, commands, agents, omp defs, opencode/kilo defs, both guards, kit-rules) is `OK`.
Proof of no write: file counts of `.agents .claude .zcode .omp .config/opencode .config/kilo .factory` identical before/after; the only paths with a newer mtime are the live harnesses' own session/log files (`~/.claude/projects/...jsonl`, `~/.zcode/cli/memory-diagnostics/*`, `~/.zcode/v2/logs/*`, `~/.factory/sessions/...`, `~/.factory/logs/droid-log-single.log`) — written by the running Claude Code / zcode / Droid sessions, not by sync.

---

## 5. Repo hygiene

`git status --short` after everything: `?? plans/model-effort-matrix.md` only. No suite writes into the tree (tests use temp repos; `.gitignore` covers `__pycache__/`, `*.pyc`, `.DS_Store`). Pre-existing `__pycache__` dirs under `skills/*/tests/` and `tools/` may gain refreshed `.pyc` files — ignored, invisible to git.

---

## 6. Resources and concurrency

- Before (09:16): `load averages: 3.65 4.07 9.05`. After (09:28): `load averages: 31.31 20.91 14.91` — the 1-minute figure was still draining the tooling suite's 12 workers.
- Memory (page size 16 KiB; `logs/00-vmstat-{before,after}.txt`): before the suites — free 41,213 pages (~0.6 GB), active 471,702 (~7.2 GB), inactive 485,423 (~7.4 GB), wired 173,636 (~2.7 GB), compressor occupied 344,955 (~5.3 GB); swapins 12,067 / swapouts 67,644 (lifetime counters). After — free 10,816 (~0.2 GB), active 403,840 (~6.1 GB), inactive 402,652 (~6.1 GB), wired 180,561 (~2.8 GB). Free pages fell while inactive fell too — file-cache reclaim, not pressure; peak RSS of any suite process stayed under 46 MB, so the suites themselves are not what consumed memory (other harness sessions were running concurrently).
- **Parallelism by default:** the seven `skills/*/tests/run.sh` and `tools/tests/run.sh` all loop `for t in tests/test_*.py; do ... "${PY[@]}" "$t" || rc=1; done` — serial, one file at a time, stdlib `unittest.main()`. No pytest, no `-j`, no `-p` anywhere. The one exception is inside `tools/tests/test_sync.py`: `workers = min(len(tasks), os.cpu_count() or 1)` → a `multiprocessing` spawn `Pool` of **12 processes on this machine** (one per test case, each owning a private repo+HOME temp pair). That single file is why the tooling suite shows 199 s user + 257 s sys over 148 s wall — it is spawn-bound (hundreds of `shasum`/`cp`/python processes per case), not CPU-bound.
- **Recommendation (12 cores / 24 GB):** run **one tooling suite at a time** — two concurrent `tools/tests/run.sh` already means 24 spawn-hungry workers on 12 cores, and the measured 115 s for `test_sync.py` would stretch for both. Skill suites are single-process and light (<= 46 MB each, <= 157 s wall), so a validator should run its skill suite(s) in parallel with the tooling suite rather than alongside another tooling suite. Practical ceiling: **2 validators concurrently**, each = tooling suite + skill suites + drift-check + check.py, i.e. about 9 minutes per full gate when alone, expect ~12–15 minutes with two. Keep `drift-check.py` (0.7 s) and `check.py` (0.07 s) last, they are trivially cheap. No memory constraint: even 12 validators would stay under 1 GB of test RSS; the limit is process-spawn throughput and the shared `/var/folders/.../T` scratch, not RAM. Note that other agent sessions (Claude Code, zcode) were active on this machine during the run — the baseline times carry that noise; re-time on a quiet machine before treating 8 min 52 s as a budget.

---

## 7. Blockers

None for the mission's tooling. One environmental item for the owner (not for an agent to fix): the real-HOME `sync.sh --check` is red only because `~/.factory/commands/` was never installed; one manual `bash tools/sync.sh` by the user clears it.

## 8. Surprises

1. **Install-mode `sync.sh` writes into the repo** (kit-rules carriers, parity replicas, root `agents/` personas), not only into `$HOME` — a temp HOME alone does not make it safe to run in the working tree; use a repo copy, as `tools/tests/test_sync.py` does.
2. `sync.sh --check` on the real `$HOME` exits 1 at HEAD (8 `MISSING ~/.factory/commands/spec-*.md`) — contrary to the expected "clean at HEAD". `spec-build.md` is reported twice because `skills/spec-build/commands/extra.txt` contains the bare name `spec-build`, which the command loop iterates a second time alongside the router file.
3. `tools/grade.py` with no flags runs `sync.sh --check` and every skill suite against the real `$HOME`/repo (reads only, but ~9 min); `--skip-suites --skip-sync` is the 1 s non-mutating mode used for the baseline above. Its `sync --check` metric counts only `STALE ` lines, so the MISSING state above scores as "0 stale".
4. `agent-defs.py` and `omp-defs.py` have no `--help` and exit 1 on it; only a usage line on a missing required arg.
5. `tools/tests/test_sync.py` silently uses all 12 cores via a spawn Pool — concurrency plans that assume "the suites are serial" are wrong for the tooling suite.
6. A fresh temp HOME skips the opencode/droid/kilo roots (harness-home gate); pre-create `$HOME/.config/opencode`, `$HOME/.factory`, `$HOME/.config/kilo` to exercise them.
7. `omp-defs.py` prints `omp def stale-check skipped — no provenance manifest in <scratch>` on every first render into an empty dir — informational, not a failure.
8. Four test files print the singular `Ran 1 test in …` (`test_migrate.py`, `test_chain.py`, `test_handshake_names.py`, `test_review_handshake.py`); a count regex of `Ran [0-9]+ tests` under-counts by 4 (1,180 vs 1,184). `spec-build/tests/test_mark.py` emits `ResourceWarning: unclosed file` on two lock tests under Python 3.15 — tests still `ok`, but it is real leaked-handle noise the mission may want to know about.
9. Nothing left running: no `ownership.py serve`, `sync.sh` or test process survived. Artifacts left on disk: the temp HOME (`/var/folders/50/64x_m34n14sdf2lmdd_c6v3m0000gp/T/tmp.0jJwen5BEL`, ~1,500 files) and `repo-copy/` under the readiness dir; both are safe to delete.
