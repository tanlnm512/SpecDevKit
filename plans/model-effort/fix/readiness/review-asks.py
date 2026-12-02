#!/usr/bin/env python3
"""Print spec-review asks from a scratch review state, with no model run.

usage: review-asks.py <repo-copy> <out-dir>

Stages exactly what skills/spec-review/tests/test_review_orchestrator.py
stages (a scratch git repo with one commit + one dirty file, then
`run-init --target diff`), then prints one ask of each kind through the
real CLI. Writes only under <out-dir>.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
ORACLE = REPO / "skills/spec-review/scripts/review_orchestrator.py"
work = OUT / "scratch-repo"
work.mkdir()
git = lambda *a: subprocess.run(["git", "-C", str(work), *a], check=True, capture_output=True)


def ok(*args):
    r = subprocess.run([sys.executable, str(ORACLE), *args],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    return json.loads(r.stdout)


git("init", "-q", "-b", "main")
git("config", "user.email", "t@example.com")
git("config", "user.name", "T")
(work / "lib.py").write_text("z = 3\n")
(work / "app.py").write_text("x = 1\n")
git("add", "-A")
git("commit", "-qm", "base")
(work / "app.py").write_text("x = 1\ny = 2\n")   # the dirty diff the readers read

run_dir = ok("run-init", "--target", "diff", "--repo", str(work))["run_dir"]
print(f"run_dir={run_dir}")
base = {"base": "HEAD", "run_dir": run_dir}
finding = {"id": "F-1", "where": "app.py:2", "what": "y", "evidence": "e", "severity": "medium",
           "lens": "security", "impact": "i", "confirmation": {"status": "verified", "note": ""}}
CASES = [
    ("lens (=kind review)", "review",
     {"files_n": 1, "lines": 1, "over_cap": False, "gate_line": "The repo's own checks all passed",
      "lens": {"focus": "logic errors."}, "intent": "add caching",
      "scout_map": {"modules": [{"name": "app", "path": "app.py", "role": "r"}],
                    "conventions": ["c1"], "riskAreas": ["ra1"]}}),
    ("triage", "triage",
     {"lens_label": "correctness", "intent": "fix bug",
      "findings": [{"where": "app.py:1", "what": "x", "evidence": "q", "severity": "high"}]}),
    ("confirm", "confirm", {"finding": finding}),
    ("fixer", "fixer", {"round": 1, "project": False, "intent": "fix",
                        "unresolved": [{"finding": {**finding, "lens": "correctness"}}]}),
    ("verify", "verify", {"project": False, "notes": "reordered guards",
                          "tracked": {"finding": {**finding, "lens": "correctness"}}}),
    ("final", "final", {"gate_line": "checks passed", "summary": [{"id": "F-1"}],
                        "intent": "x", "scout_map": None}),
]
report = []
for label, kind, extra in CASES:
    d = ok("ask", "--kind", kind, "--ctx", json.dumps({**base, **extra}))
    (OUT / f"ask-{kind}.md").write_text(d["ask"], encoding="utf-8")
    lines = d["ask"].splitlines()
    report.append(f"\n### {label}  -> {OUT / f'ask-{kind}.md'}  ({len(d['ask'])} chars, "
                  f"{len(lines)} lines)")
    for ln in lines[:14]:
        report.append("    " + ln)
    report.append("    -- lines naming role/lens/mode/model/effort:")
    hits = [ln for ln in lines if re.search(
        r"(?i)\b(role|lens|mode|model|effort|reasoning|thinking)\b", ln)]
    for ln in hits[:12]:
        report.append("    " + ln[:160])
    if not hits:
        report.append("    (none)")

# the fast-mode general system prompt: a *system*, not an ask kind
d = ok("systems")
# `general` is a dict {label,name(system),system,focus}: the fast-mode lens
(OUT / "system-general.md").write_text(d["general"]["system"], encoding="utf-8")
(OUT / "system-general.json").write_text(json.dumps(d["general"], indent=1), encoding="utf-8")
report.append(f"\n### system: general (fast mode)  -> {OUT / 'system-general.md'}  "
              f"({len(d['general']['system'])} chars; keys {sorted(d['general'])})")
report.append("    systems keys: " + ", ".join(sorted(d)))
for ln in d["general"]["system"].splitlines()[:10]:
    report.append("    " + ln)
for k in ("scout", "triage", "fixer", "fix_review", "confirm", "verify"):
    (OUT / f"system-{k}.md").write_text(d[k], encoding="utf-8")

# batch shape: one probe, a wave of asks
d = ok("ask", "--kind", "batch", "--ctx", json.dumps({"batch": [
    {"kind": "triage", "ctx": {"lens_label": "correctness", "findings": []}},
    {"kind": "scout", "ctx": {"base": "HEAD", "project": False, "files": ["app.py"],
                              "run_dir": run_dir}}]}))
report.append(f"\n### batch  -> {len(d['asks'])} asks, lengths "
              + ", ".join(str(len(a)) for a in d["asks"]))
(OUT / "batch.json").write_text(json.dumps(d, indent=1), encoding="utf-8")

(OUT / "ask-headers.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
print("\n".join(report))
