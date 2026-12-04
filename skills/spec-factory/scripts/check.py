#!/usr/bin/env python3
"""check.py — the spec-factory contract validator.

The mechanical criteria the spec station and the contract gate read
(run.md § The engine): intent — exists, filled, 0 open markers, a
Baseline; contract — the headers are on-vocabulary, the tier's files
exist and are filled, FR/NFR ids are unique, every TC proves an
existing requirement and has exactly one owner, every task cites an
existing requirement, every task carries a `Touches:` line, the
burndown-free task list is well-formed. `--contract-only` additionally
fails when `Status: approved` and the lock's fingerprint differs.

Usage: check.py <spec> [--intent-only | --contract-only] [--json]
Exit:  0 = green · 1 = any failure (FAIL lines, or --json problems)
       · 2 = usage
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contract  # noqa: E402
import docstate  # noqa: E402

INTENT_SUMMARY = ("intent.md exists, is filled, holds no open NEEDS "
                  "CLARIFICATION marker, and carries a Baseline")
CONTRACT_SUMMARY = ("headers on-vocabulary; the tier's files exist and are "
                    "filled; FR/NFR ids unique; every TC proves an existing "
                    "requirement and has exactly one owner; every task "
                    "cites an existing requirement and carries a Touches: "
                    "line; the task list is well-formed")
ONE_REQ = re.compile(r"(?:FR|NFR)-\d{3}")
DECISION_REF = re.compile(r"\bD-\d{2,4}\b")
# A line that names a task id but is not a checkbox entry — the
# burndown-free list has exactly one shape.
TASKISH = re.compile(r"^- .*\bT\d{3}\b")


def intent_problems(specdir: Path) -> list[dict]:
    """Every failing discover criterion (the station reason names only
    the first; the validator reports them all)."""
    intent = docstate.read_intent(specdir)
    problems = []
    if not intent.get("exists"):
        return [{"section": "intent", "message": "intent.md missing"}]
    if intent.get("empty"):
        problems.append({"section": "intent",
                         "message": "intent.md is empty"})
    if intent.get("placeholders"):
        problems.append({"section": "intent",
                         "message": "a template placeholder survived in "
                                    "intent.md: "
                                    + docstate.placeholder_shown(
                                        intent["placeholders"][0])})
    if intent.get("open_markers"):
        problems.append({"section": "intent",
                         "message": f"{intent['open_markers']} open NEEDS "
                                    "CLARIFICATION marker(s)"})
    if not intent.get("baseline"):
        problems.append({"section": "intent",
                         "message": "no **Baseline** line"})
    return problems


def _filled(path: Path) -> str | None:
    """Why `path` is not a filled artifact, or None when it is."""
    if not path.is_file():
        return "missing"
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        return "empty"
    found = docstate.PLACEHOLDER.search(docstate.strip_comments(text))
    if found:
        return ("a template placeholder survived: "
                + docstate.placeholder_shown(found.group(0)))
    return None


def _header_problems(spec: dict) -> list[dict]:
    problems = []
    if not spec.get("text", "").lstrip().startswith("# "):
        problems.append({"section": "headers",
                         "message": "spec.md must open with a `# ` title"})

    def check(key: str, value: str | None, words: tuple[str, ...],
              required: bool) -> None:
        if value is None:
            if required:
                problems.append({"section": "headers",
                                 "message": f"**{key}** header missing"})
            return
        if value not in words:
            problems.append({"section": "headers",
                             "message": f"**{key}** `{value}` is "
                                        "off-vocabulary"})

    check("Status", spec["status"], contract.STATUS_WORDS, True)
    check("Type", spec["type"], contract.WORK_TYPES, True)
    check("Tier", spec["tier"], contract.TIER_WORDS, True)
    check("Risk", spec["risk"], contract.RISK_WORDS, False)
    if spec["surfaces"] is not None:
        for surface in spec["surfaces"]:
            if surface not in contract.SURFACES:
                problems.append({"section": "headers",
                                 "message": f"surface `{surface}` is "
                                            "off-vocabulary"})
    if spec["checks"] is None:
        problems.append({"section": "headers",
                         "message": "**Checks** header missing"})
    elif not spec["checks"].strip():
        problems.append({"section": "headers",
                         "message": "**Checks** header is empty"})
    return problems


def _file_problems(specdir: Path, spec: dict, tasks: dict,
                   tests: dict) -> list[dict]:
    problems = []
    why = _filled(Path(specdir) / "spec.md")
    if why:
        problems.append({"section": "files", "message": f"spec.md {why}"})
    tier = spec["tier"] or "full"
    if tier == "tiny":
        for name in ("tech.md", "tasks.md", "tests.md"):
            if (Path(specdir) / name).is_file():
                problems.append({"section": "files",
                                 "message": f"tier tiny carries no {name}"})
        if spec.get("tasks_section") is None:
            problems.append({"section": "files",
                             "message": "spec.md carries no `## Tasks` "
                                        "section"})
        elif not spec["tasks_section"].strip():
            problems.append({"section": "files",
                             "message": "`## Tasks` is empty"})
        if spec.get("tests_section") is not None \
                and not spec["tests_section"].strip():
            problems.append({"section": "files",
                             "message": "`## Tests` is empty"})
    else:
        for name in ("tech.md", "tasks.md", "tests.md"):
            why = _filled(Path(specdir) / name)
            if why:
                problems.append({"section": "files",
                                 "message": f"{name} {why}"})
        why = _filled(Path(specdir) / "ux.md")
        if why and (Path(specdir) / "ux.md").exists() and why != "missing":
            problems.append({"section": "files",
                             "message": f"ux.md {why}"})
    if tier == "full" and not problems:
        if not tasks.get("exists") or not tasks.get("entries"):
            problems.append({"section": "files",
                             "message": "tasks.md carries no task entry"})
        if not tests.get("exists") or not tests.get("entries"):
            problems.append({"section": "files",
                             "message": "tests.md carries no test case"})
    if tier == "tiny" and not problems and tasks.get("exists") \
            and not tasks.get("entries"):
        problems.append({"section": "files",
                         "message": "`## Tasks` carries no task entry"})
    return problems


def _requirement_problems(spec: dict) -> tuple[list[dict], set[str]]:
    ids = docstate.requirement_ids(spec.get("text", ""))
    problems = []
    seen: set[str] = set()
    for rid in ids:
        if rid in seen:
            problems.append({"section": "requirements",
                             "message": f"{rid} is defined twice"})
        seen.add(rid)
    return problems, seen


def _test_problems(tests: dict, requirements: set[str],
                   tasks: dict) -> list[dict]:
    problems = []
    owners: dict[str, list[str]] = {}
    for entry in (tasks.get("entries") or []):
        if not entry.get("id") or entry.get("struck"):
            continue
        for tc in entry.get("proves", []):
            owners.setdefault(tc, []).append(entry["id"])
    seen: set[str] = set()
    for tc in (tests.get("entries") or []):
        if tc["id"] in seen:
            problems.append({"section": "tests",
                             "message": f"{tc['id']} is defined twice"})
            continue
        seen.add(tc["id"])
        proves = tc.get("proves")
        if proves is None:
            problems.append({"section": "tests",
                             "message": f"{tc['id']} carries no "
                                        "**Proves** line"})
            continue
        if not ONE_REQ.fullmatch(proves.strip()):
            problems.append({"section": "tests",
                             "message": f"{tc['id']} proves `{proves}` — "
                                        "not a single requirement id"})
            continue
        if proves.strip() not in requirements:
            problems.append({"section": "tests",
                             "message": f"{tc['id']} proves {proves}, "
                                        "which spec.md does not define"})
        holder = owners.get(tc["id"], [])
        if len(holder) == 0:
            problems.append({"section": "tests",
                             "message": f"{tc['id']} has no owning task"})
        elif len(holder) > 1:
            problems.append({"section": "tests",
                             "message": f"{tc['id']} is owned by "
                                        f"{' and '.join(holder)}"})
    return problems


def _task_problems(tasks: dict, requirements: set[str]) -> list[dict]:
    problems = []
    seen: set[str] = set()
    for entry in (tasks.get("entries") or []):
        tid = entry.get("id")
        if tid is None:
            problems.append({"section": "tasks",
                             "message": f"a task entry carries no id: "
                                        f"`{entry['first_line']}`"})
            continue
        if tid in seen:
            problems.append({"section": "tasks",
                             "message": f"{tid} is listed twice"})
        seen.add(tid)
        if entry.get("struck"):
            if not DECISION_REF.search(entry["first_line"]):
                problems.append({"section": "tasks",
                                 "message": f"{tid} is struck without the "
                                            "D-### that killed it"})
            continue
        if not entry.get("cites"):
            problems.append({"section": "tasks",
                             "message": f"{tid} cites no requirement"})
        for cite in entry.get("cites", []):
            if cite not in requirements:
                problems.append({"section": "tasks",
                                 "message": f"{tid} cites {cite}, which "
                                            "spec.md does not define"})
        if not entry.get("touches"):
            problems.append({"section": "tasks",
                             "message": f"{tid} carries no Touches: line"})
    return problems


def _shape_problems(spec: dict, tasks: dict) -> list[dict]:
    """Lines inside the task list that name a task id outside the
    checkbox entry shape — the burndown-free list has one shape."""
    problems = []
    tier = (spec.get("tier") or "full") if spec.get("exists") else "full"
    if tier == "tiny":
        body = spec.get("tasks_section") or ""
        offset = (spec.get("tasks_section_line") or 0) + 1
    else:
        body = tasks.get("text") or ""
        offset = 1
    for i, line in enumerate(
            docstate.strip_comments(body).splitlines(), offset):
        if TASKISH.match(line) and not docstate.ENTRY_LINE.match(line):
            problems.append({"section": "tasks",
                             "message": f"line {i} names a task outside "
                                        f"the entry shape: `{line.strip()}`"})
    return problems


def contract_problems(specdir: Path, lock_drift: bool = False) -> list[dict]:
    """Every failing contract criterion; `lock_drift` adds the
    approved-but-drifted check (--contract-only's addition)."""
    spec = docstate.read_spec(specdir)
    if not spec.get("exists"):
        return [{"section": "files", "message": "spec.md missing"}]
    tasks = docstate.read_tasks(specdir)
    tests = docstate.read_tests(specdir)
    problems = _header_problems(spec)
    problems += _file_problems(specdir, spec, tasks, tests)
    req_problems, requirements = _requirement_problems(spec)
    problems += req_problems
    problems += _test_problems(tests, requirements, tasks)
    problems += _task_problems(tasks, requirements)
    problems += _shape_problems(spec, tasks)
    if lock_drift and spec["status"] == "approved":
        state = docstate.read_contract(specdir)
        lock = state["lock"]
        if lock.get("parse_error"):
            problems.append({"section": "lock",
                             "message": lock["parse_error"]})
        elif lock.get("exists") and lock.get("fingerprint") is not None \
                and lock["fingerprint"] != state["current"]:
            problems.append({"section": "lock",
                             "message": "contract drift since approval"})
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="check a spec dir against the run contract's "
                    "mechanical criteria")
    parser.add_argument("spec", help="spec dir, specs/<name>, or bare name")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--intent-only", action="store_true")
    mode.add_argument("--contract-only", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    specdir = docstate.find_spec(args.spec)
    problems: list[dict] = []
    if specdir is None:
        problems = [{"section": "spec",
                     "message": f"unknown spec: {args.spec}"}]
    else:
        if not args.contract_only:
            problems += intent_problems(specdir)
        if not args.intent_only:
            problems += contract_problems(specdir,
                                          lock_drift=args.contract_only)

    if args.json:
        print(json.dumps({"ok": not problems, "problems": problems}))
    else:
        for problem in problems:
            print(f"FAIL {problem['section']}: {problem['message']}")
        if not problems:
            if args.intent_only:
                summary = INTENT_SUMMARY
            elif args.contract_only:
                summary = CONTRACT_SUMMARY
            else:
                summary = INTENT_SUMMARY + "; " + CONTRACT_SUMMARY
            print(f"PASS {specdir.name if specdir else args.spec}: {summary}")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
