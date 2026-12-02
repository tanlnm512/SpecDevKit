#!/usr/bin/env python3
"""Emit every spawn-payload kind the kit can produce without a model run.

usage: emit-payloads.py <repo-copy> <out-dir>

Reuses spec-build's own test fixtures (copy_fixture / hand_docset /
record_approval / edit_tasks) so the docsets are exactly the ones the
suite proves. Nothing touches $HOME: telemetry goes to <out>/telemetry
via KIT_TELEMETRY_DIR, payloads go to <out>/payloads/<kind>/, and every
docset is a scratch copy under <out>/scratch/.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
TEL = OUT / "telemetry"
TEL.mkdir(exist_ok=True)
sys.path.insert(0, str(REPO / "skills" / "spec-build" / "tests"))
os.chdir(REPO)  # _approval and friends resolve paths relative to cwd
import test_execute_gates as fx  # noqa: E402

DESIGN_GRAPH = REPO / "skills/spec-design/scripts/graph.py"
BUILD_GRAPH = fx.GRAPH
ENV = dict(os.environ, KIT_TELEMETRY_DIR=str(TEL), KIT_TELEMETRY="off")
SCRATCH = OUT / "scratch"
SCRATCH.mkdir(exist_ok=True)
PAY = OUT / "payloads"
PAY.mkdir(exist_ok=True)
report = []


def run(graph, spec, *args):
    r = subprocess.run([sys.executable, str(graph), str(spec), *args],
                       capture_output=True, text=True, timeout=300, env=ENV)
    print(f"$ graph.py <{spec.name}> {' '.join(args)}\n  exit={r.returncode}")
    for ln in (r.stdout + r.stderr).splitlines():
        if ln.strip():
            print("  | " + ln)
    return r


def headers(path, out_txt):
    text = Path(path).read_text(encoding="utf-8")
    out_txt.write_text(text, encoding="utf-8")
    head = text.split("## Input payload", 1)[0]
    keys = []
    body = text.split("## Input payload", 1)[1].split("## Brief", 1)[0]
    for ln in (text.split("\n\n", 1)[0].splitlines() + head.splitlines()[1:]
               + ["    -- input payload --"] + body.splitlines()):
        s = ln.strip()
        if re.match(r"^- (spec_dir|repo|skill_dir|Model|Role|Lens|Mode|"
                    r"Effort|Task|Rounds|Fix round|Delta|Work type|Docset)",
                    s) or s.startswith("## Lens"):
            keys.append(ln)
        if s.startswith("## Brief"):
            break
    return keys


def show(kind, path):
    (PAY / kind).mkdir(parents=True, exist_ok=True)
    dst = PAY / kind / Path(path).name
    shutil.copyfile(path, dst)
    report.append(f"\n### {kind}  ({dst.name} <- {Path(path).parent.name}/)")
    for ln in headers(path, dst):
        report.append("    " + ln)


# --- 1. design-wave payloads via --repair (single-node, works in/out of
# the frontier) on a copy of the shipped example -----------------------
ex = SCRATCH / "design-example"
shutil.copytree(REPO / "skills/spec-design/examples/mini-spec", ex)
spec = ex / "specs" / "mini-spec"
for node in ("tech", "research", "qa", "approve"):
    r = run(DESIGN_GRAPH, spec, "--emit-spawns", "--repair", node,
            "--wave-dir", str(SCRATCH / f"emit-design-{node}"))
    files = sorted((SCRATCH / f"emit-design-{node}").glob("*.md")) if r.returncode == 0 else []
    if files:
        show(f"design-{node}", files[0])
        if node == "approve":  # auditor contract mode: full input header
            report.append("    --- input payload head:")
            for ln in files[0].read_text(encoding="utf-8").split(
                    "## Input payload", 1)[1].splitlines()[:25]:
                report.append("    " + ln)

# --- 2. execute payloads from spec-build's fixture -------------------------
tmp = SCRATCH / "build"
tmp.mkdir()
spec = fx.copy_fixture(tmp)              # mini-spec copy + repo
fx.set_status(spec, "approved")
r = run(BUILD_GRAPH, spec, "--span", "execute", "--emit-spawns",
        "--wave-dir", str(SCRATCH / "emit-execute-r1"))
for f in sorted((SCRATCH / "emit-execute-r1").glob("implementer-*.md")):
    show("execute-r1", f)

# round 4 (model step) — the fixture test_execute_gates.py:806-825 pins the
# `(fix 4/5)` marker; the task line is the fixture's `- [ ] T001 [P] ...`
tp = spec / "task.md"
tp.write_text(re.sub(r"^(- \[ \] T001 \[P\])",
                     r"\1 (fix 4/5)", tp.read_text(encoding="utf-8"),
                     count=1, flags=re.M), encoding="utf-8")
assert "(fix 4/5)" in tp.read_text(encoding="utf-8")
r = run(BUILD_GRAPH, spec, "--span", "execute", "--emit-spawns",
        "--wave-dir", str(SCRATCH / "emit-execute-r4"))
for f in sorted((SCRATCH / "emit-execute-r4").glob("implementer-*.md")):
    show("execute-r4", f)
r = run(BUILD_GRAPH, spec, "--span", "execute", "--emit-spawns",
        "--native-agents", "--wave-dir", str(SCRATCH / "emit-execute-r4-native"))
for f in sorted((SCRATCH / "emit-execute-r4-native").glob("implementer-*.md")):
    show("execute-r4-native", f)

# --- 3. reviewer-diff.md (tick-commit) --------------------------------------
tmp2 = SCRATCH / "build-landed"
tmp2.mkdir()
spec2 = fx.copy_fixture(tmp2, "landed")
fx.set_status(spec2, "approved")
fx.land_all_tasks(spec2)
r = run(BUILD_GRAPH, spec2, "--span", "execute", "--emit-spawns",
        "--wave-dir", str(SCRATCH / "emit-reviewer-diff"))
for f in sorted((SCRATCH / "emit-reviewer-diff").glob("*.md")):
    show("reviewer-diff", f)

(OUT / "payload-headers.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
print("\n==== header report written to", OUT / "payload-headers.txt")
