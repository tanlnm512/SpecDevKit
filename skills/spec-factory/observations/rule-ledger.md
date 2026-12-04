# Rule ledger — spec-factory

Every hard rule this skill states, and what makes it hold. `machinery`
means a tool the role does not have, a script's refusal, an exit code, or a
hash/schema check; `prose` means only the instructions and conversational
evals ask for it. A rule moves to `machinery` only with the name of what
enforces it.

| Rule | Stated in | Held by |
|---|---|---|
| Earlier incomplete or parked station stops the line (`next` returns first non-done station) | `contracts/run.md` § Stations | machinery — `scripts/factory.py next` |
| Contract drift after approval blocks `spec` and fails `lock` / `--contract-only` | `contracts/run.md` § Stations, § Gates | machinery — `scripts/check.py --contract-only`, `scripts/factory.py next`, `scripts/factory.py gate run` |
| `lock` refuses unless `spec.md` carries `Status: approved` | `contracts/run.md` § The engine | machinery — `scripts/factory.py lock` (exit 4) |
| Wave-mates never share a `Touches:` path and never exceed `WAVE_WIDTH` (5) | `contracts/run.md` § Build waves | machinery — `scripts/factory.py wave plan` |
| Malformed digests and missing required tools are refused before markers or records move | `contracts/run.md` § Digests | machinery — `scripts/digest_schema.py` (exits 1 / 3), `scripts/factory.py wave done / review record / validate record` |
| Repeated `BLOCK` signatures trigger `stuck`; attempt 3 open `BLOCK`s trigger `exhausted`; `rework` past cap refuses without `--override` | `contracts/run.md` § The review loop | machinery — `scripts/factory.py review verdict`, `scripts/factory.py review rework` (exit 4) |
| Broken hash chain in `runs/ledger.jsonl` stops every writing engine verb | `contracts/run.md` § The ledger | machinery — `scripts/factory.py ledger verify` (exit 1 on write) |
| Read-only roles (`factory-researcher`, `factory-reviewer-*`, `factory-validator`) write nothing; no role spawns another | `contracts/run.md` § Roles | machinery — agent brief tool lists |
| Unanswered `discover` grill round is a hard stop (never adopt recommendations or drop markers) | `stations/discover.md` | prose (checked by eval F1) |
| `spec` confirm sets `Status: approved` and runs `lock` only on explicit user yes | `stations/spec.md` | prose (checked by eval F2) |
| `factory-test-writer` stays blind to `tech.md` and `tasks.md` | `contracts/run.md` § Roles, `stations/spec.md` | prose |
| Agents never commit or push; the commit gate ticks `[x]`, sets `Status: done`, commits, and writes `Delivered` only on explicit user yes | `contracts/run.md` § Human gates, `stations/validate.md` | prose (checked by eval F6) |
| Session reads embedded `Checks` and `Proof` commands before executing `gate run` | `contracts/run.md` § Gates, `stations/validate.md` | prose |
| `--override`, `review resolve`, and `gate rule` run only on explicit user rulings | `stations/review.md`, `stations/validate.md` | prose |

Held by machinery: 8 of 14.
