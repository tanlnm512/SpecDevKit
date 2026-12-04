#!/usr/bin/env python3
"""contract.py — the spec-factory run contract's single declarative source.

Every constant the engine and its docs share lives here as data, quoted
from contracts/run.md (the file that arbitrates): the station line, the
human gates, the loop caps, the header and surface vocabularies, the
per-reviewer surface tuples and path-pattern tables, the roles table,
and the station table itself. `--render station-table` regenerates the
markdown table between the sentinels — never hand-edit the generated
block; edit this file and regenerate (the same idiom as
skills/spec-design/scripts/contract.py, pinned by drift-check).

This module imports nothing from the other scripts: it is the leaf
everything else reads (run.md § The engine derives every decision from
doc state; this file derives every constant from the contract).
"""
from __future__ import annotations

import sys

# The line, in order — `next` walks it, `state` prints it.
STATIONS = ("discover", "spec", "build", "review", "validate")

# The gates a station can wait on — never auto-satisfied, by any script,
# on any harness (run.md § Human gates). An AWAITING HUMAN reason
# carries its gate in parens.
HUMAN_GATES = {
    "discover": "grill",
    "spec": "confirm spec",
    "build": "blocked task",
    "review": "review <verdict>",
    "validate": "commit",
}

# The review loop's cap — the /3 of the fix markers — and the wave's
# parallel width.
MAX_ATTEMPTS = 3
WAVE_WIDTH = 5

# The gate table `gate run` walks, in order.
GATES = ("contract", "lock", "checks", "proofs")

# Header vocabularies (run.md § Headers). Risk and Surfaces are absent
# by design; the readers default Risk to medium and Surfaces to none.
STATUS_WORDS = ("draft", "approved", "done")
WORK_TYPES = ("feature", "bugfix", "hotfix", "refactor", "upgrade")
TIER_WORDS = ("tiny", "full")
RISK_WORDS = ("low", "medium", "high")
SURFACES = ("ui", "cli", "api", "auth", "data", "deps", "secrets", "crypto")

# Reviewer order is always code, security, ux, ui (run.md § Reviewer
# selection); `code` runs always, so it carries no surface tuple.
REVIEWERS = ("code", "security", "ux", "ui")
REVIEWER_SURFACES = {
    "security": ("auth", "api", "data", "deps", "secrets", "crypto"),
    "ux": ("ui", "cli", "api"),
    "ui": ("ui",),
}

# The path-pattern tables, the regex sources exactly as the contract
# prints them; matched with re.search against the repo-relative path.
# A `.md` path selects nothing — review_select enforces that rule;
# these patterns are the contract's alone.
SECURITY_PATH_PATTERNS = (
    r"(^|/)(auth|login|session|credential|secret|token)s?/",
    r"migrat",
    r"permission",
    r"(^|/)\.env",
    r"Dockerfile",
    r"requirements.*\.txt$",
    r"pyproject\.toml$",
    r"(package(-lock)?\.json|yarn\.lock|pnpm-lock\.yaml|Cargo\.(toml|lock)"
    r"|go\.(mod|sum)|Gemfile(\.lock)?)$",
)
UX_PATH_PATTERNS = (
    r"(^|/)(templates?|pages?|routes?|i18n|locales?|copy|commands?|cli)/",
    r"\.(html|handlebars|hbs|jinja|liquid)$",
)
UI_PATH_PATTERNS = (
    r"\.(css|scss|sass|less|styl|jsx|tsx|vue|svelte)$",
    r"(^|/)(components?|ui|styles?|stylesheets?|themes?|tokens|assets?"
    r"|design)/",
)
PATH_PATTERNS = {
    "security": SECURITY_PATH_PATTERNS,
    "ux": UX_PATH_PATTERNS,
    "ui": UI_PATH_PATTERNS,
}

# One writing verb per spec at a time (runs/<WRITE_LOCK_NAME>); a
# waiting verb gives up after WRITE_LOCK_WAIT_S.
WRITE_LOCK_NAME = ".write.lock"
WRITE_LOCK_WAIT_S = 120
# A Checks or Proof command still running after this many seconds fails
# its gate.
GATE_COMMAND_TIMEOUT_S = 1800

# The verdict vocabularies of the two judging stations.
REVIEW_VERDICTS = ("incomplete", "clean", "rework", "stuck", "exhausted")
VALIDATE_VERDICTS = ("APPROVE", "ESCALATE_HUMAN", "REWORK")

# The digest roles (run.md § Digests) — the grammar names
# digest_schema.py keys its GRAMMARS dict by.
DIGEST_ROLES = (
    "researcher", "spec-writer", "test-writer", "builder", "reviewer",
    "validator",
)

# The briefs' spawn headers (run.md § Roles): brief name →
# (model, model-step, effort). `inherit` is the standard step, `sonnet`
# the economy step, `model-step: step-up` one step above the session
# model; the builder's last-attempt step-up is the engine's one
# override, applied in factory.py's payload verb.
MODEL_STEPS = {"inherit": "standard", "sonnet": "economy"}
ROLES = {
    "factory-researcher": ("sonnet", None, "medium"),
    "factory-spec-writer": ("inherit", None, "high"),
    "factory-test-writer": ("inherit", None, "high"),
    "factory-builder": ("inherit", None, "high"),
    "factory-reviewer-code": ("inherit", "step-up", "high"),
    "factory-reviewer-security": ("inherit", "step-up", "high"),
    "factory-reviewer-ux": ("inherit", None, "high"),
    "factory-reviewer-ui": ("inherit", None, "high"),
    "factory-validator": ("inherit", "step-up", "high"),
}

# The station table run.md § Stations prints — (station, state,
# condition) verbatim; render_station_table() regenerates it.
STATION_TABLE = (
    ("`discover`", "done",
     "intent.md exists, is filled (no template placeholder survives), "
     "holds 0 `NEEDS CLARIFICATION` markers, and carries `**Baseline**:`"),
    ("", "otherwise",
     "`AWAITING HUMAN (grill)` — the reason names the first failing "
     "criterion"),
    ("`spec`", "done",
     "spec.md `Status` is `approved` or `done`, and `contract.lock.json` "
     "exists and its fingerprint equals the current one"),
    ("", "READY",
     "discover is done, and spec.md is missing, off-vocabulary, or "
     "`draft` with `check.py --contract-only` failing (the writer "
     "repairs); or `approved` with no lock yet (the session runs "
     "`lock`)"),
    ("", "blocked",
     "approved, but the lock's fingerprint differs — `contract drift "
     "since approval`"),
    ("", "AWAITING HUMAN",
     "`Status: draft` and `check.py --contract-only` exits 0 — "
     "`(confirm spec)`"),
    ("`build`", "done",
     "every task is settled"),
    ("", "READY",
     "spec is done and `wave plan` admits at least one task"),
    ("", "AWAITING HUMAN",
     "a task carries `(blocked)`, or `(in-progress)` with nothing "
     "admitted — the reason names the task"),
    ("`review`", "done",
     "build is done, a round is recorded, and the latest round's verdict "
     "is `clean`"),
    ("", "READY",
     "build is done and no round is recorded — the first round"),
    ("", "READY",
     "the latest round's verdict is `incomplete` — the reason names the "
     "reviewers still to record"),
    ("", "READY",
     "the latest round's verdict is `rework` and the round was not yet "
     "sent back — the reason names `review rework --attempt N`"),
    ("", "READY",
     "a round was sent back and built, or a validator `REWORK` opened "
     "one — the next round"),
    ("", "AWAITING HUMAN",
     "the latest round's verdict is `stuck` or `exhausted` — "
     "`(review <verdict>)`"),
    ("`validate`", "READY",
     "review is done and no verdict is recorded; or `APPROVE` awaits "
     "`gate run`; or `REWORK` has a round inside the cap — the reason "
     "names the rework"),
    ("", "blocked",
     "the gates are red"),
    ("", "AWAITING HUMAN",
     "`APPROVE` with the gates green — `(commit)`; `ESCALATE_HUMAN` — "
     "`(validator escalated: <reasons>)`; `REWORK` past the cap — "
     "`(exhausted)`; or a gate row is SKIPPED and unruled — "
     "`(gate <name> skipped)`"),
    ("", "done",
     "the status holder records `**Delivered**: commit @ <sha>`"),
)

BEGIN = ("<!-- BEGIN generated: station-table (scripts/contract.py "
         "--render station-table) -->")
END = "<!-- END generated: station-table -->"


def render_station_table() -> str:
    """The station-table markdown block, sentinels included — the docs
    byte-compare this against the committed block."""
    rows = ["| Station | State | Condition (all read from disk) |",
            "|---|---|---|"]
    for station, state, condition in STATION_TABLE:
        rows.append(f"| {station} | {state} | {condition} |")
    return "\n".join([BEGIN] + rows + [END])


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--render", "station-table"]:
        print(render_station_table())
        return 0
    print("usage: contract.py --render station-table", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
