#!/usr/bin/env python3
"""digest_schema.py — one grammar per digest role; a digest is never
half-parsed.

Every factory role's digest grammar lives here as data, quoted from
contracts/run.md § Digests: the `digest: <key value> · <key value> · …`
line each role's reply carries. validate returns a digest's problems;
parse returns its fields, only when there are none. Strict: every key
present, in order, no unknown key, every value of its kind. A line
value ends where the next key begins, so free text may hold a ` · `;
a typed value may not, and the last key takes the rest of the line and
so may hold no separator at all. A reviewer's counts are read against
the finding lines that follow its digest line — the counts must match
the lines listed, and every finding line must carry the digest's lens.

The capability handshake rides the same line: a role opens its reply —
and its digest file, above the `digest:` line — with `tools: <the
tools it actually holds>`; every grammar ignores that line, and a
report that lacks a required tool is a failed spawn — refused (exit
3), never acted on, never a fix round.

Usage: digest_schema.py validate <role> [<variant>] [file] [--require-tools]

  file defaults to stdin. Roles: researcher; spec-writer; test-writer;
  builder; reviewer (variants code security ux ui); validator.
Exit:  0 = valid · 1 = malformed (the problems printed) · 2 = usage
       · 3 = --require-tools: the `tools:` line lacks a required tool
"""
from __future__ import annotations

import re
import sys
from collections import namedtuple
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import contract  # noqa: E402

USAGE = "Usage:" + __doc__.split("Usage:", 1)[1].split("Exit:", 1)[0].rstrip()
REQUIRE_TOOLS_FLAG = "--require-tools"

Kind = namedtuple("Kind", "expect pattern")


def _kind(expect: str, pattern: str) -> Kind:
    return Kind(expect, re.compile(pattern))


def _enum(*words: str) -> Kind:
    return _kind(" | ".join(words),
                 "|".join(re.escape(word) for word in words))


TEXT = _kind("a non-empty text", r"\S.*")
INT = _kind("a count", r"\d+")
TASK = _kind("a task id (T###)", r"T\d{3}")
STATUS = _kind("`implemented`, `already-satisfied` or `blocked:<why>`",
               r"implemented|already-satisfied|blocked:\s*\S.*")
DEVIATION = _kind("`none`, `scope:<paths>` or `spec-defect:<why>`",
                  r"none|(?P<kind>scope|spec-defect):\s*\S.*")
NOTE = _kind("`none` or a short text", r"none|\S.*")
ANSWERED = _kind("`<n> answered / <n> open`",
                 r"\d+\s+answered\s*/\s*\d+\s+open")
RATIO = _kind("`<n>/<total>`", r"\d+\s*/\s*\d+")
GATES = _kind("`<n>/<n> green`", r"\d+\s*/\s*\d+\s+green")
VERDICT = _enum(*contract.VALIDATE_VERDICTS)
TIER = _enum("tiny", "full")
RISK = _enum("low", "medium", "high")
_surface_words = "|".join(re.escape(s) for s in contract.SURFACES)
SURFACES_LIST = _kind(
    "a surface list or `none`",
    rf"none|(?:{_surface_words})(?:(?:\s*,\s*|\s+)(?:{_surface_words}))*")

LENSES = contract.REVIEWERS


def _reviewer_line(lens: str) -> tuple:
    return (("lens", _enum(lens)), ("BLOCK", INT), ("WARN", INT),
            ("NIT", INT))


GRAMMARS: dict = {
    "researcher": {None: (
        ("sources", INT), ("questions", ANSWERED), ("gaps", INT))},
    "spec-writer": {None: (
        ("tier", TIER), ("FRs", INT), ("tasks", INT), ("TCs", INT),
        ("surfaces", SURFACES_LIST), ("risk", RISK),
        ("ungrounded", TEXT))},
    "test-writer": {None: (
        ("TCs", INT), ("requirement coverage", RATIO),
        ("untestable", TEXT))},
    "builder": {None: (
        ("task", TASK), ("status", STATUS), ("files", INT),
        ("commit-line", TEXT), ("deviation", DEVIATION), ("note", NOTE))},
    "reviewer": {lens: _reviewer_line(lens) for lens in LENSES},
    "validator": {None: (
        ("verdict", VERDICT), ("gates", GATES), ("blocks", INT),
        ("deviations", INT), ("reasons", TEXT))},
}

# The finding-line grammar: `F-<lens>-<nn> · <BLOCK|WARN|NIT> ·
# <path:line> · <rule> · <what>` — <nn> is two digits or more, a rule
# id is its rubric's number (CODE-01, SEC-01, UX-01, UI-01).
FINDING = re.compile(
    rf"F-(?P<lens>{'|'.join(LENSES)})-(?P<nn>\d{{2,}})\s*\u00b7\s*"
    rf"(?P<level>BLOCK|WARN|NIT)\s*\u00b7\s*(?P<path>\S+):(?P<line>\d+)"
    rf"\s*\u00b7\s*(?P<rule>(?:CODE|SEC|UX|UI)-\d{{2,}})\s*\u00b7\s*"
    rf"(?P<what>\S.*)")
FINDINGISH = re.compile(rf"F-(?:{'|'.join(LENSES)})-\d+")

# Each requirement is the tool names that satisfy it, any one of them
# (run.md § Roles' tools column); a missing WebSearch degrades
# research, it does not void the artifact.
REQUIRED_TOOLS = {
    "researcher": (("Read",),),
    "spec-writer": (("Write", "Edit"),),
    "test-writer": (("Write", "Edit"),),
    "builder": (("Write", "Edit"), ("Bash",)),
    "reviewer": (("Read",),),
    "validator": (("Read",),),
}

# The roles are the contract's (run.md § Digests): one it names
# without a grammar or a tool requirement — or a table for a role it
# does not name — stops the module here.
if tuple(GRAMMARS) != contract.DIGEST_ROLES \
        or tuple(REQUIRED_TOOLS) != contract.DIGEST_ROLES:
    raise RuntimeError("digest tables do not match contract.DIGEST_ROLES")

# A required tool is met by any name a kit def dialect maps it to — a
# builder spawned on Droid reports Execute and Create, and is not short
# a tool.
TOOL_ALIASES = {
    "Write": ("Create", "ApplyPatch"),
    "Bash": ("Execute",),
}

LEAD = re.compile(r"^[ \t>*`-]+")
SEP = re.compile(r"[ \t]*\u00b7[ \t]*")
QUOTE = re.compile(r"^(?:[ \t]*>)+[ \t]?")
TOOLS_KEY = "tools"


def _stripped(raw: str) -> str:
    lead = LEAD.match(raw)
    line = raw[lead.end():].rstrip() if lead else raw.rstrip()
    closing = "".join(c for c in "`*" if lead and c in lead.group(0))
    return line.rstrip(closing).rstrip() if closing else line


def digest_lines(text: str) -> list[tuple[int, str]]:
    """(offset, line) of every `digest:` line in `text`, markup
    stripped."""
    out = []
    offset = 0
    for raw in text.splitlines(keepends=True):
        line = _stripped(raw)
        if line.startswith("digest:"):
            out.append((offset, line))
        offset += len(raw)
    return out


def _opening(text: str) -> str:
    """The line the reply opens with, markup off — blank lines are not
    it."""
    for raw in text.splitlines():
        line = _stripped(raw)
        if line.strip():
            return line
    return ""


def tools_report(text: str) -> set[str]:
    """The tools the role reports holding — the names on the line the
    reply opens with when it is a `tools:` line; empty otherwise. A
    report is the agent's claim, never a fact the kit asserts."""
    line = _opening(text)
    is_report = line[:len(TOOLS_KEY) + 1].casefold() == TOOLS_KEY + ":"
    if not is_report:
        return set()
    names = []
    for item in line[len(TOOLS_KEY) + 1:].split(","):
        name = item.strip().rstrip(".,").strip().strip("`").strip()
        if name and name.casefold() not in {n.casefold() for n in names}:
            names.append(name)
    return set(names)


def tools_missing(role: str, reported: set[str]) -> tuple[str, ...]:
    """The requirements of `role` the report leaves unmet, each spelled
    as its alternatives."""
    held = {name.casefold() for name in reported}
    missing = []
    for names in REQUIRED_TOOLS[role]:
        spelled = {n.casefold() for name in names
                   for n in (name, *TOOL_ALIASES.get(name, ()))}
        if not held & spelled:
            missing.append(" or ".join(names))
    return tuple(missing)


def tools_refusal(role: str, reported: set[str],
                  missing: tuple[str, ...]) -> str:
    wanted = ", ".join(missing)
    return (f"capability handshake failed: {role} reported tools "
            f"`{', '.join(sorted(reported)) or 'none'}` — the {role} role "
            f"requires `{wanted}` — spawn again on a type or harness "
            "that holds the tool; a failed spawn, not a fix round")


def _value_problem(name: str, kind: Kind, value: str,
                   matched: bool = True) -> str | None:
    if not value:
        return f"`{name}` needs a value"
    return None if matched else \
        f"`{name}` expects {kind.expect}, got `{value}`"


def _at(text: str, pos: int, key: str) -> bool:
    return text.startswith(key, pos) and (
        len(text) == pos + len(key) or text[pos + len(key)] in " \t")


def _next_key(body: str, start: int, keys: list[str],
              base: int) -> tuple[int, int, int] | None:
    for sep in SEP.finditer(body, start):
        for offset, key in enumerate(keys):
            if _at(body, sep.end(), key):
                return sep.start(), sep.end(), base + offset
    return None


def _parse_line(grammar: tuple, line: str) -> tuple[dict, list[str]]:
    body = line[len("digest:"):].lstrip()
    keys = [key for key, _pattern in grammar]
    fields: dict = {}
    problems: list[str] = []
    index = pos = 0
    while index < len(grammar):
        key, kind = grammar[index]
        if not _at(body, pos, key):
            found = _next_key(body, pos, keys[index:], index)
            if found is None:
                problems.append(f"`{key}` missing")
                break
            _end, nxt, at = found
            if at == index:
                skipped = SEP.split(body[pos:nxt].strip(), 1)[0]
                problems.append(f"unknown segment `{skipped}` before "
                                f"`{key}`")
            else:
                problems.append(
                    f"`{key}` missing — `{keys[at]}` follows "
                    f"`{keys[index - 1] if index else 'digest:'}`")
            pos, index = nxt, at
            continue
        start = pos + len(key)
        found = _next_key(body, start, keys[index + 1:], index + 1)
        end, nxt = found[:2] if found else (len(body), len(body))
        value = body[start:end].strip()
        match = kind.pattern.fullmatch(value)
        problem = _value_problem(key, kind, value, match is not None)
        if not problem and index == len(grammar) - 1 and SEP.search(value):
            problem = (f"`{key}` is the line's last key and holds no ` · ` "
                       f"— got `{value}`")
        if problem:
            problems.append(problem)
        else:
            fields[key] = value
            if match and "kind" in match.groupdict():
                fields[key + "_kind"] = match["kind"]
        pos, index = nxt, index + 1
    return fields, problems


def _around(text: str, offset: int) -> str:
    end = text.find("\n", offset)
    return text[:offset] + text[end:] if end != -1 else text[:offset]


def _listed_problems(variant: str, fields: dict,
                     around: str) -> list[str]:
    """A reviewer's counts against the finding lines its reply lists
    beside the digest — every finding line must carry the digest's lens
    and fit the grammar."""
    problems: list[str] = []
    counts = {"BLOCK": 0, "WARN": 0, "NIT": 0}
    for raw in around.splitlines():
        line = _stripped(QUOTE.sub("", raw))
        if not line.startswith("F-"):
            continue
        m = FINDING.fullmatch(line)
        if m is None:
            problems.append(f"malformed finding line: `{line}`")
            continue
        if m["lens"] != variant:
            problems.append(f"finding F-{m['lens']}-{m['nn']} does not "
                            f"carry lens {variant}")
            continue
        counts[m["level"]] += 1
    for level in ("BLOCK", "WARN", "NIT"):
        if int(fields[level]) != counts[level]:
            problems.append(f"`{level}` counts {fields[level]} but "
                            f"{counts[level]} finding line(s) follow the "
                            "digest")
    return problems


def _variants(schemas: dict, variant: str | None) -> list:
    return list(schemas) if variant is None else [variant]


def _label(role: str, variant: str | None) -> str:
    return f"{role} {variant}" if variant else role


def _prefixed(schemas: dict, variant, problem: str) -> str:
    return f"{variant}: {problem}" if len(schemas) > 1 else problem


def _check(role: str, variant: str | None, text: str) -> tuple:
    schemas = GRAMMARS[role]
    if variant is not None and variant not in schemas:
        raise KeyError(variant)
    lines = digest_lines(text)
    if not lines:
        return None, ["no `digest:` line"]
    wanted = _variants(schemas, variant)
    hits: dict = {}
    order: list = []
    problems: list[str] = []
    for _offset, line in lines:
        attempts = [(name, *_parse_line(schemas[name], line))
                    for name in schemas]
        made = next((a for a in attempts if not a[2]), None)
        if made is None:
            shown = attempts if variant is None else [
                a for a in attempts if a[0] == variant]
            name, _fields, trouble = min(shown, key=lambda a: len(a[2]))
            problems += [_prefixed(schemas, name, p) for p in trouble]
        elif made[0] in wanted:
            hits.setdefault(made[0], []).append(made[1])
            order.append(made[0])
    for name, found in hits.items():
        if len(found) > 1:
            problems.append(f"{len(found)} `digest:` lines match "
                            f"{_label(role, name)} — one expected")
    if variant is not None and not hits and not problems:
        problems.append(f"no `digest:` line for {_label(role, variant)}")
    if problems:
        return None, problems
    fields = {**hits[order[0]][0], "variant": order[0]}
    if role == "reviewer":
        trouble = _listed_problems(order[0], fields,
                                   _around(text, lines[0][0]))
        return (None, trouble) if trouble else (fields, [])
    return fields, []


def validate(role: str, variant: str | None = None,
             text: str = "") -> list[str]:
    """A digest's problems against its role's schema — empty means
    valid."""
    if role not in GRAMMARS:
        raise KeyError(f"no digest schema for role {role!r}")
    return _check(role, variant, text)[1]


def parse(role: str, variant: str | None = None,
          text: str = "") -> dict | None:
    """A valid digest's fields — each value verbatim, `variant` naming
    the lens it matched — or None; never a partial one."""
    if role not in GRAMMARS:
        raise KeyError(f"no digest schema for role {role!r}")
    return _check(role, variant, text)[0]


def parse_findings(text: str, lens: str) -> list[dict]:
    """The finding lines a (validated) reviewer reply lists — the raw
    line preserved verbatim beside its fields. Assumes validate() has
    passed: a malformed line is not re-detected here."""
    out = []
    for raw in text.splitlines():
        line = _stripped(QUOTE.sub("", raw))
        m = FINDING.fullmatch(line) if line.startswith("F-") else None
        if m and m["lens"] == lens:
            out.append({
                "id": f"F-{m['lens']}-{m['nn']}", "level": m["level"],
                "path": m["path"], "line": m["line"], "rule": m["rule"],
                "what": m["what"], "line_text": line,
            })
    return out


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    require_tools = REQUIRE_TOOLS_FLAG in argv[2:]
    argv = argv[:2] + [a for a in argv[2:] if a != REQUIRE_TOOLS_FLAG]
    if len(argv) < 2 or len(argv) > 4 or argv[0] != "validate" \
            or argv[1] not in GRAMMARS:
        print(USAGE, file=sys.stderr)
        return 2
    role, args = argv[1], argv[2:]
    schemas = GRAMMARS[role]
    variant = None
    if len(schemas) > 1 and args and args[0] in schemas:
        variant, args = args[0], args[1:]
    if len(schemas) > 1 and variant is None and len(args) > 1:
        print(f"unknown {role} variant `{args[0]}` — variants: "
              f"{', '.join(schemas)}", file=sys.stderr)
        return 2
    if len(args) > 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = (Path(args[0]).read_text(encoding="utf-8", errors="replace")
                if args else sys.stdin.read())
    except OSError:
        print(f"cannot read {args[0]}", file=sys.stderr)
        return 2
    problems = validate(role, variant, text)
    if problems:
        print("\n".join(f"malformed: {p}" for p in problems))
        return 1
    reported = tools_report(text)
    missing = tools_missing(role, reported) if require_tools else ()
    if missing:
        print(tools_refusal(role, reported, missing))
        return 3
    matched = parse(role, variant, text) or {}
    print(f"valid: {_label(role, variant or matched.get('variant'))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
