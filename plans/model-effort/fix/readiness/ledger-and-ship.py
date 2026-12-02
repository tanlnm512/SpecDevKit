#!/usr/bin/env python3
"""Produce one mark.py ledger row pair (claim → land) from a staged spec
dir, plus spec-ship's `pr-body --json` (the integrator's pr-text input).

usage: ledger-and-ship.py <repo-copy> <out-dir>

Staging follows skills/spec-build/tests/test_mark.py::RunLedgerTests
(copy_fixture → set_status approved → make_wave → claim --wave → land)
and skills/spec-ship/tests/test_ship.py::ShipTests.deliver (tiny tier).
Writes only under <out-dir>; telemetry is relocated.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "skills" / "spec-build" / "tests"))
os.chdir(REPO)
import test_mark as mk  # noqa: E402

tmp = OUT / "scratch-ledger"
tmp.mkdir()
mk.TEL = tmp / "tel"
env = dict(os.environ, KIT_TELEMETRY_DIR=str(tmp / "tel"), KIT_TELEMETRY="on")
rep = []


def mark(spec, *args):
    r = mk.run_mark(spec, *args, tel=tmp / "tel")
    print(f"$ mark.py {' '.join(args[:1])} <spec> {' '.join(args[1:])}\n  exit={r.returncode}")
    for ln in (r.stdout + r.stderr).splitlines():
        print("  | " + ln)
    return r


spec = mk.hand_fixture(tmp, "hand")   # T001's proof is a one-liner (no pytest)
wave = mk.make_wave(spec, "T001")
mark(spec, "claim", "--wave", str(wave), "--run-id", "r-ab12", "--harness", "claude-code")
rep.append("## ledger after claim")
for ln in (spec / "runs" / "ledger.jsonl").read_text().splitlines():
    rep.append("    " + ln)

# the digest the land gate reads (test_mark.py: digest_file + GREEN_DIGEST)
mk.digest_file(spec, 4, mk.GREEN_DIGEST)
r = mark(spec, "land", "T001")
rep.append("## ledger after land")
rows = [json.loads(ln) for ln in (spec / "runs" / "ledger.jsonl").read_text().splitlines()]
for d in rows:
    rep.append("    " + json.dumps(d))
rep.append("\n## field order as written, per event")
seen = {}
for d in rows:
    seen.setdefault(d["event"], list(d))
for ev, keys in seen.items():
    rep.append(f"    {ev}: " + ", ".join(keys))

(OUT / "ledger.jsonl").write_text((spec / "runs" / "ledger.jsonl").read_text())
(OUT / "ledger-report.txt").write_text("\n".join(rep) + "\n")
print("\n".join(rep))

# --- spec-ship pr-body --json (integrator pr-text input) -------------------
print("\n==== spec-ship pr-body --json")
sys.path.insert(0, str(REPO / "skills" / "spec-ship" / "tests"))
import test_ship as ts  # noqa: E402

case = ts.ShipTests("test_pr_body_renders_every_contract_section") \
    if hasattr(ts, "ShipTests") else None
if case is None:
    cls = next(c for n, c in vars(ts).items()
               if isinstance(c, type) and hasattr(c, "deliver") and n.endswith("Tests"))
    case = cls("test_pr_body_renders_the_tiny_fallbacks")
case.setUp()
try:
    case.deliver()
    r = ts.ship(case.root, "pr-body", "demo", "--base", "main", "--json")
    print(f"exit={r.returncode}")
    (OUT / "ship-pr-body.json").write_text(r.stdout)
    d = json.loads(r.stdout)
    print("keys:", sorted(d))
    print("title:", d.get("title"))
    print("body head:", "\n  ".join(d.get("body", "").splitlines()[:8]))
finally:
    case.doCleanups()
