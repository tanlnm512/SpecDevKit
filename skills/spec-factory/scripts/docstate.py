#!/usr/bin/env python3
"""docstate.py — the readers: doc state under specs/<name>/ as data.

Every decision the engine makes is derived from doc state (run.md's
one rule); these readers are the single place that turns the files into
that state, so the validators and the engine can never drift apart on
what the docs say. Pure tolerance rules: a missing file reads
{"exists": False}, a malformed ledger row is skipped and never raised
on, a malformed JSON record carries its parse_error instead of blowing
up. Python is stdlib-only (C-06) and nothing here calls a harness or
branches on one (C-03).

No CLI: exit-code contracts live in check.py and factory.py.
"""
from __future__ import annotations

import fnmatch
import glob
import hashlib
import json
import posixpath
import re
from pathlib import Path

# --- shared line shapes -------------------------------------------------

# Template placeholders: an angle-bracketed run of prose — <name>,
# <YYYY-MM-DD>, or a sentence that wraps onto the next line. Not a
# placeholder: a word character before `<` (a generic such as
# Promise<string>), an HTML element (real markup), or a CommonMark
# autolink (<https://…>, <user@example.com>).
_HTML_ELEMENTS = (
    "a", "abbr", "address", "area", "article", "aside", "audio", "b",
    "base", "bdi", "bdo", "blockquote", "body", "br", "button", "canvas",
    "caption", "cite", "code", "col", "colgroup", "data", "datalist",
    "dd", "del", "details", "dfn", "dialog", "div", "dl", "dt", "em",
    "embed", "fieldset", "figcaption", "figure", "footer", "form",
    "h1", "h2", "h3", "h4", "h5", "h6", "head", "header", "hgroup",
    "hr", "html", "i", "iframe", "img", "input", "ins", "kbd", "label",
    "legend", "li", "link", "main", "map", "mark", "menu", "meta",
    "meter", "nav", "noscript", "object", "ol", "optgroup", "option",
    "output", "p", "param", "picture", "pre", "progress", "q", "rp",
    "rt", "ruby", "s", "samp", "script", "search", "section", "select",
    "slot", "small", "source", "span", "strong", "style", "sub",
    "summary", "sup", "table", "tbody", "td", "template", "textarea",
    "tfoot", "th", "thead", "time", "title", "tr", "track", "u", "ul",
    "var", "video", "wbr")
_AUTOLINK = (r"(?!(?:[a-z][a-z0-9+.-]*:)?[^<>\s@]*@[^<>\s]*>"
             r"|[a-z][a-z0-9+.-]*://[^<>\s]*>)")
# The body's bound keeps an unclosed `<` in prose from swallowing the page.
PLACEHOLDER = re.compile(
    r"(?<!\w)<" + _AUTOLINK
    + r"(?!(?:%s)[\s/>])[A-Za-z][^<>]{2,199}>" % "|".join(_HTML_ELEMENTS))
NEEDS_CLARIFICATION = "NEEDS CLARIFICATION"
# Whatever sits inside an HTML comment (<!-- … -->) is prose: the
# engine never parses an entry, an id, or a placeholder from it
# (run.md § Tasks).
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)

# spec.md / intent.md bold-key headers (backticked words tolerated).
STATUS_LINE = re.compile(r"(?m)^\*\*Status\*\*:[ \t]*`?([A-Za-z]+)")
TYPE_LINE = re.compile(r"(?m)^\*\*Type\*\*:[ \t]*`?([A-Za-z]+)")
TIER_LINE = re.compile(r"(?m)^\*\*Tier\*\*:[ \t]*`?([A-Za-z]+)")
RISK_LINE = re.compile(r"(?m)^\*\*Risk\*\*:[ \t]*`?([A-Za-z]+)")
SURFACES_LINE = re.compile(r"(?m)^\*\*Surfaces\*\*:[ \t]*(.+)$")
CHECKS_LINE = re.compile(r"(?m)^\*\*Checks\*\*:[ \t]*(.*)$")
# The delivery record — `commit @ <sha>` (or `commit @ -` without git).
DELIVERED_LINE = re.compile(
    r"Delivered\*\*{0,2}\s*:\s*commit\s+@\s*`?([0-9a-f]{7,40}|-)")
# intent.md's baseline — <version @ sha>; the unfilled template's
# placeholder has no hex and cannot match.
BASELINE_LINE = re.compile(
    r"\*\*Baseline\*\*\s*:([^@\n]*)@\s*`?([0-9a-f]{7,40}|-)`?(?=$|[\s`>])")

# Task entries: the checkbox line anchors the entry; markers follow the
# id in any order; Touches:/Proves: are indented sub-lines.
ENTRY_LINE = re.compile(r"(?m)^- \[([ x])\] (.*)$")
TOUCHES_LINE = re.compile(r"^\s+(?:-\s*)?Touches:\s*(.+)$")
PROVES_LINE = re.compile(r"^\s+(?:-\s*)?Proves:\s*(.+)$")
TASK_ID = re.compile(r"\b(T\d{3})\b")
TC_ID = re.compile(r"\b(TC-\d{3})\b")
AFTER_LINE = re.compile(r"\(after\s+([^)]+)\)")
CITE_LINE = re.compile(r"\b((?:FR|NFR)-\d{3})\b")
STRIKETHROUGH = re.compile(r"~~[^~]+~~")
MARKER_IN_PROGRESS = "(in-progress)"
MARKER_IMPLEMENTED = "(implemented)"
MARKER_BLOCKED = "(blocked)"
FIX_OPEN = re.compile(r"\(fix\s+(\d+)/\d+\)")
FIX_CLOSED = re.compile(r"\(fixed\s+(\d+)/\d+\)")

# Test cases: the TC head opens a block; Proves names one requirement,
# Proof carries the command (or MANUAL — <why>).
TC_HEAD = re.compile(r"^###\s+(TC-\d{3})\s*(?:\u2014|-)?\s*(.*)$")
TC_PROVES = re.compile(r"^\s*-\s*\*\*Proves\*\*:\s*(.+)$")
TC_PROOF = re.compile(r"^\s*-\s*\*\*Proof\*\*:\s*(.+)$")

# Requirements are defined on one line shape in spec.md.
REQUIREMENT_DEF = re.compile(r"(?m)^-\s+\*\*((?:FR|NFR)-\d{3})\*\*")

TASKS_HEADING = "## Tasks"
TESTS_HEADING = "## Tests"


# --- locating things ----------------------------------------------------

def find_repo_root(start: Path | str | None = None) -> Path | None:
    """The nearest ancestor holding .git, else None."""
    base = Path(start) if start is not None else Path.cwd()
    for d in (base, *base.parents):
        if (d / ".git").exists():
            return d.resolve()
    return None


def find_spec(name: str, start: Path | str | None = None) -> Path | None:
    """Resolve `<spec>`: a spec dir, specs/<name>, or a bare name under
    the nearest specs/ — None when nothing matches (an unknown spec)."""
    direct = Path(name)
    if direct.is_dir():
        return direct.resolve()
    base = Path(start) if start is not None else Path.cwd()
    for ancestor in (base, *base.parents):
        candidate = ancestor / "specs" / name
        if candidate.is_dir():
            return candidate.resolve()
    return None


# --- the spec dir's files ------------------------------------------------

def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def strip_comments(text: str) -> str:
    """`text` with every HTML comment blanked — the newlines the comment
    held stay, so line indexes into the stripped text still address the
    original file."""
    return HTML_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def placeholder_shown(token: str) -> str:
    """A matched placeholder on one line — its line breaks collapsed."""
    return " ".join(token.split())


def read_intent(specdir: Path) -> dict:
    """intent.md — discover's artifact, read for the discover station."""
    path = Path(specdir) / "intent.md"
    if not path.is_file():
        return {"exists": False}
    text = _read_text(path)
    baseline = BASELINE_LINE.search(text)
    typ = TYPE_LINE.search(text)
    return {
        "exists": True,
        "path": path,
        "text": text,
        "empty": not text.strip(),
        "placeholders": PLACEHOLDER.findall(strip_comments(text)),
        "open_markers": text.count(NEEDS_CLARIFICATION),
        "baseline": baseline is not None,
        "type": typ.group(1).lower() if typ else None,
    }


def discover_state(intent: dict) -> tuple[bool, str]:
    """(done, first failing criterion) of the discover station — the
    contract's four criteria, in its order."""
    if not intent.get("exists"):
        return False, "intent.md missing"
    if intent.get("empty"):
        return False, "intent.md is empty"
    if intent.get("placeholders"):
        return False, ("a template placeholder survived in intent.md: "
                       + placeholder_shown(intent["placeholders"][0]))
    if intent.get("open_markers"):
        return False, (f"{intent['open_markers']} open NEEDS "
                       "CLARIFICATION marker(s)")
    if not intent.get("baseline"):
        return False, "no **Baseline** line"
    return True, "intent complete"


def _section(text: str, heading: str) -> tuple[str, int] | None:
    """(section text, 0-based line index of its body) of the first
    `## <heading>` section, ending at the next `## ` heading."""
    lines = text.splitlines()
    start = end = None
    for i, line in enumerate(lines):
        if start is None:
            if line.strip() == heading:
                start = i + 1
        elif line.startswith("## "):
            end = i
            break
    if start is None:
        return None
    body = lines[start:end]
    return "\n".join(body), start


def read_spec(specdir: Path) -> dict:
    """spec.md — the contract head, headers verbatim (None when absent;
    defaults are the callers' business, so the checker can refuse the
    absent header by name)."""
    path = Path(specdir) / "spec.md"
    if not path.is_file():
        return {"exists": False}
    text = _read_text(path)

    def word(pattern: re.Pattern) -> str | None:
        m = pattern.search(text)
        return m.group(1) if m else None

    surfaces = None
    m = SURFACES_LINE.search(text)
    if m:
        surfaces = [s.strip("`")
                    for s in re.split(r"[,\s]+", m.group(1).strip())]
        surfaces = [s for s in surfaces if s]
        if surfaces == ["none"]:
            surfaces = []
    delivered = DELIVERED_LINE.search(text)
    tasks = _section(text, TASKS_HEADING)
    tests = _section(text, TESTS_HEADING)
    return {
        "exists": True,
        "path": path,
        "text": text,
        "status": word(STATUS_LINE),
        "type": word(TYPE_LINE),
        "tier": word(TIER_LINE),
        "risk": word(RISK_LINE),
        "surfaces": surfaces,
        "checks": (CHECKS_LINE.search(text).group(1).strip()
                   if CHECKS_LINE.search(text) else None),
        "delivered": (delivered.group(1) if delivered else None),
        "tasks_section": tasks[0] if tasks else None,
        "tasks_section_line": tasks[1] if tasks else None,
        "tests_section": tests[0] if tests else None,
        "tests_section_line": tests[1] if tests else None,
    }


def checks_command(checks: str | None) -> tuple[str | None, str | None]:
    """(command, skip-why) of a `**Checks**:` value — `none — <why>`
    records the skip, anything else is the command."""
    if checks is None:
        return None, None
    # Backticks come off first: the contract prints the skip form
    # quoted the same way it prints the command.
    value = checks.strip().strip("`").strip()
    if not value:
        return None, None
    if re.match(r"none(?:$|[\s\u2014-])", value, re.IGNORECASE):
        why = value[4:].strip().lstrip("\u2014-").strip()
        return None, why or "none"
    return value, None


def requirement_ids(spec_text: str) -> list[str]:
    """FR/NFR ids in definition order, duplicates included — the
    checker reports the duplicates, the reader keeps the order."""
    if not spec_text:
        return []
    return REQUIREMENT_DEF.findall(strip_comments(spec_text))


def _parse_task_entries(lines: list[str], base: int) -> list[dict]:
    """Task entries from a line list; `base` is the line index of
    lines[0] inside the holder file, so entry["line"] addresses the
    file the markers are written into."""
    anchors = [(i, m) for i, line in enumerate(lines)
               for m in ENTRY_LINE.finditer(line)]
    entries = []
    for pos, (i, m) in enumerate(anchors):
        first = m.group(0).rstrip()
        struck = bool(STRIKETHROUGH.search(first))
        idm = TASK_ID.search(first)
        opens = {int(n) for n in FIX_OPEN.findall(first)}
        closes = {int(n) for n in FIX_CLOSED.findall(first)}
        open_rounds = sorted(opens - closes)
        block_end = anchors[pos + 1][0] if pos + 1 < len(anchors) \
            else len(lines)
        touches: list[str] = []
        proves: list[str] = []
        block_lines = [first]
        for sub in lines[i + 1:block_end]:
            if not sub.strip():
                break
            block_lines.append(sub.rstrip())
            tm = TOUCHES_LINE.match(sub)
            if tm:
                touches += [t.strip().strip("`").strip()
                            for t in tm.group(1).split(",")]
                touches = [t for t in touches if t]
                continue
            pm = PROVES_LINE.match(sub)
            if pm:
                proves += TC_ID.findall(pm.group(1))
        after: list[str] = []
        for group in AFTER_LINE.findall(first):
            after += TASK_ID.findall(group)
        markers = any([MARKER_IN_PROGRESS in first,
                       MARKER_IMPLEMENTED in first,
                       MARKER_BLOCKED in first,
                       bool(opens), bool(closes)])
        entries.append({
            "id": idm.group(1) if idm else None,
            "line": base + i,
            "first_line": first,
            "block": "\n".join(block_lines),
            "done": m.group(1) == "x",
            "struck": struck,
            "in_progress": MARKER_IN_PROGRESS in first,
            "implemented": MARKER_IMPLEMENTED in first,
            "blocked": MARKER_BLOCKED in first,
            "open_round": open_rounds[0] if open_rounds else None,
            "closed_rounds": sorted(closes),
            "has_marker": markers,
            "after": after,
            "cites": CITE_LINE.findall(first),
            "touches": touches,
            "proves": proves,
        })
    return entries


def read_tasks(specdir: Path) -> dict:
    """The status holder and its entries — tasks.md at full tier,
    spec.md § Tasks at tiny. `text` is the FULL holder file and each
    entry's `line` indexes it, so the engine's marker writes land in
    the file the entries were read from."""
    spec = read_spec(specdir)
    if not spec.get("exists"):
        return {"exists": False}
    tier = spec.get("tier") or "full"
    delivered = None
    if tier == "tiny":
        if spec.get("tasks_section") is None:
            return {"exists": False}
        path = spec["path"]
        text = spec["text"]
        entries = _parse_task_entries(
            strip_comments(spec["tasks_section"]).splitlines(),
            spec["tasks_section_line"])
        dm = DELIVERED_LINE.search(text)
        delivered = dm.group(1) if dm else None
    else:
        path = Path(specdir) / "tasks.md"
        if not path.is_file():
            return {"exists": False}
        text = _read_text(path)
        entries = _parse_task_entries(strip_comments(text).splitlines(), 0)
        dm = DELIVERED_LINE.search(text)
        delivered = dm.group(1) if dm else None
    return {"exists": True, "path": path, "text": text,
            "entries": entries, "delivered": delivered}


def _parse_test_cases(lines: list[str]) -> list[dict]:
    cases = []
    current = None
    for line in lines:
        head = TC_HEAD.match(line.strip())
        if head and line[:1] != " ":
            if current:
                cases.append(current)
            current = {"id": head.group(1), "name": head.group(2).strip(),
                       "proves": None, "proof": None, "manual": False,
                       "manual_why": None}
            continue
        if current is None:
            continue
        pm = TC_PROVES.match(line)
        if pm:
            current["proves"] = pm.group(1).strip()
            continue
        fm = TC_PROOF.match(line)
        if fm:
            value = fm.group(1).strip()
            if value.upper().startswith("MANUAL"):
                current["manual"] = True
                current["manual_why"] = value[6:].strip().lstrip(
                    "\u2014-").strip() or None
            else:
                current["proof"] = value.strip("`").strip()
    if current:
        cases.append(current)
    return cases


def read_tests(specdir: Path) -> dict:
    """The TC list — tests.md at full tier, spec.md § Tests at tiny
    (where it is optional; absent reads not-existing)."""
    spec = read_spec(specdir)
    if not spec.get("exists"):
        return {"exists": False}
    tier = spec.get("tier") or "full"
    if tier == "tiny":
        if spec.get("tests_section") is None:
            return {"exists": False}
        return {"exists": True, "path": spec["path"],
                "entries": _parse_test_cases(
                    strip_comments(spec["tests_section"]).splitlines())}
    path = Path(specdir) / "tests.md"
    if not path.is_file():
        return {"exists": False}
    return {"exists": True, "path": path,
            "entries": _parse_test_cases(
                strip_comments(_read_text(path)).splitlines())}


# --- the contract fingerprint -------------------------------------------

# The files the fingerprint covers: the contract as agreed. The status
# holder is among them but is hashed frozen — the engine's markers, the
# checkbox ticks, the Status header and the Delivered record are the
# run's bookkeeping, not the agreement, so their motion never reads as
# drift.
CONTRACT_FILES = ("spec.md", "tech.md", "tasks.md", "tests.md", "ux.md")
MARKER_TOKEN = re.compile(
    r"[ \t]*\((?:in-progress|implemented|blocked|fix \d+/\d+|fixed \d+/\d+)\)")
DELIVERED_ROW = re.compile(r"(?m)^\*\*Delivered\*\*.*\n?")
STATUS_ROW = re.compile(r"(?m)^\*\*Status\*\*.*\n?")
TICKED_BOX = re.compile(r"- \[x\]")


def frozen(text: str) -> str:
    """A status holder's text with the run's mutable bookkeeping
    stripped — what the fingerprint hashes."""
    text = MARKER_TOKEN.sub("", text)
    text = DELIVERED_ROW.sub("", text)
    text = STATUS_ROW.sub("", text)
    text = TICKED_BOX.sub("- [ ]", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _sha(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def row_sha(row: dict) -> str:
    """The sha256 of a ledger row's canonical JSON without its sha."""
    return _sha(canonical_json({k: v for k, v in row.items()
                                if k != "sha"}))


def contract_fingerprint(specdir: Path) -> str:
    """The contract's fingerprint: sha256 over each existing contract
    file's (name, content sha), sorted by name — spec.md's Status line
    and the status holder's mutable bookkeeping stripped so status
    transitions, markers, ticks, and Delivered never read as drift."""
    spec = read_spec(specdir)
    tier = (spec.get("tier") or "full") if spec.get("exists") else "full"
    holder = "spec.md" if tier == "tiny" else "tasks.md"
    parts = []
    for name in sorted(CONTRACT_FILES):
        path = Path(specdir) / name
        if not path.is_file():
            continue
        text = _read_text(path)
        if name == holder:
            text = frozen(text)
        elif name == "spec.md":
            text = STATUS_ROW.sub("", text)
        parts.append([name, _sha(text)])
    return _sha(canonical_json(parts))


def read_contract(specdir: Path) -> dict:
    """The current fingerprint and the lock's record of it."""
    lock_path = Path(specdir) / "contract.lock.json"
    lock: dict = {"exists": False}
    if lock_path.is_file():
        try:
            raw = json.loads(lock_path.read_text(encoding="utf-8",
                                                 errors="replace"))
        except ValueError:
            raw = None
        if not isinstance(raw, dict):
            lock = {"exists": True,
                    "parse_error": "contract.lock.json is not a JSON object"}
        else:
            lock = {"exists": True,
                    "fingerprint": raw.get("fingerprint"),
                    "base": raw.get("base"),
                    "locked_at": raw.get("locked_at")}
    return {"exists": True, "current": contract_fingerprint(specdir),
            "lock": lock}


# --- the records under runs/ ---------------------------------------------

LEDGER_KEYS = {"ts", "kind", "spec", "data", "prev", "sha"}
# The records a ledger row vouches for, by path under the spec dir: a
# row's data.records maps each one it wrote to its sha256 (None when it
# removed the file), so an edit outside the engine breaks the ledger.
RECORD_FILES = ("contract.lock.json", "runs/review.json",
                "runs/validate.json")


def file_sha(path: Path) -> str | None:
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def _record_problem(specdir: Path, rows: list[dict]) -> str | None:
    expected: dict[str, str | None] = {}
    for row in rows:
        records = row["data"].get("records")
        if isinstance(records, dict):
            expected.update(records)
    for name in RECORD_FILES:
        if file_sha(Path(specdir) / name) != expected.get(name):
            return (f"{name} does not match its last ledger record — "
                    "edited outside the engine, or a write was cut off "
                    "before its ledger row")
    return None


def read_ledger(specdir: Path) -> dict:
    """runs/ledger.jsonl with its chain check: the parseable rows (a
    malformed row is skipped, never raised on), the chain's validity,
    and the first broken link — None problem + valid True is green,
    also when no ledger exists yet."""
    path = Path(specdir) / "runs" / "ledger.jsonl"
    if not path.is_file():
        problem = _record_problem(specdir, [])
        return {"exists": False, "rows": [], "valid": problem is None,
                "problem": problem}
    parsed: list[tuple[int, dict]] = []
    problem = None
    for n, line in enumerate(path.read_text(
            encoding="utf-8", errors="replace").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or not LEDGER_KEYS <= set(row) \
                    or not isinstance(row.get("data"), dict):
                raise ValueError(line)
        except ValueError:
            if problem is None:
                problem = f"row {n} is malformed"
            continue
        parsed.append((n, row))
    valid = problem is None
    prev = "genesis"
    for n, row in parsed:
        if row.get("prev") != prev:
            valid = False
            problem = problem or (f"row {n}: prev {row.get('prev')!r} does "
                                  f"not follow {prev!r}")
            break
        if row_sha(row) != row.get("sha"):
            valid = False
            problem = problem or f"row {n}: sha does not match its content"
            break
        prev = row["sha"]
    if valid:
        problem = _record_problem(specdir, [row for _, row in parsed])
        valid = problem is None
    return {"exists": True, "rows": [row for _, row in parsed],
            "valid": valid, "problem": problem}


def read_review(specdir: Path) -> dict:
    """runs/review.json — the review loop's record: one entry per
    attempt, each holding the reviewers' recorded findings."""
    path = Path(specdir) / "runs" / "review.json"
    if not path.is_file():
        return {"exists": False, "attempts": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8",
                                         errors="replace"))
    except ValueError:
        return {"exists": True, "attempts": [],
                "parse_error": "review.json is not valid JSON"}
    attempts = data.get("attempts") if isinstance(data, dict) else None
    return {"exists": True, "attempts": attempts if isinstance(
        attempts, list) else []}


def read_validate(specdir: Path) -> dict:
    """runs/validate.json — the validator's recorded verdict."""
    path = Path(specdir) / "runs" / "validate.json"
    if not path.is_file():
        return {"exists": False}
    try:
        data = json.loads(path.read_text(encoding="utf-8",
                                         errors="replace"))
    except ValueError:
        return {"exists": True, "parse_error":
                "validate.json is not valid JSON"}
    if not isinstance(data, dict):
        return {"exists": True, "verdict": None}
    return {"exists": True, "verdict": data.get("verdict"),
            "reasons": data.get("reasons"), "recorded": data.get("recorded")}


# --- Touches expansion ----------------------------------------------------

def _norm_touch(entry: str) -> str:
    return posixpath.normpath(entry.strip())


def expand_touches(repo_root: Path | None, touches: list[str]) -> set[str]:
    """A task's path set: the union of its Touches entries, as
    repo-relative, posix-normalized paths — a glob expands against the
    repo, a directory is every file under it, a plain path is itself
    (existing or not); no Touches line is an empty set."""
    root = Path(repo_root) if repo_root else Path.cwd()
    out: set[str] = set()

    def rel(p: Path) -> str:
        try:
            r = p.resolve().relative_to(root.resolve())
        except ValueError:
            r = p
        return r.as_posix()

    for entry in touches or []:
        entry = (entry or "").strip()
        if not entry:
            continue
        p = root / entry
        if _is_pattern(entry) and not p.exists():
            for hit in glob.glob(str(root / entry), recursive=True):
                hp = Path(hit)
                if hp.is_file():
                    out.add(rel(hp))
            continue
        if p.is_dir():
            for hit in p.rglob("*"):
                if hit.is_file():
                    out.add(rel(hit))
        else:
            out.add(_norm_touch(entry))
    return out


def _within(path: str, parent: str) -> bool:
    return parent in ("", ".") or path == parent \
        or path.startswith(parent + "/")


# Only `*` and `?` make an entry a pattern when entries are compared:
# brackets alone are a literal path such as a Next.js `app/[id]/` dir.
def _is_pattern(entry: str) -> bool:
    return "*" in entry or "?" in entry


def _segment_matches(literal: str, pattern: str) -> bool:
    return fnmatch.fnmatchcase(literal, pattern) if _is_pattern(pattern) \
        else literal == pattern


def _path_matches(lit: list[str], pat: list[str], prefix_ok: bool) -> bool:
    """Whether segments `lit` match glob segments `pat` (`**` spans any
    number of segments); with `prefix_ok`, `lit` may also be a directory
    holding a match."""
    if not lit:
        return not pat or prefix_ok or all(seg == "**" for seg in pat)
    if not pat:
        return False
    if pat[0] == "**":
        return _path_matches(lit, pat[1:], prefix_ok) \
            or _path_matches(lit[1:], pat, prefix_ok)
    return _segment_matches(lit[0], pat[0]) \
        and _path_matches(lit[1:], pat[1:], prefix_ok)


def _segments_meet(x: str, y: str) -> bool:
    if not _is_pattern(x) or not _is_pattern(y):
        literal, other = (x, y) if not _is_pattern(x) else (y, x)
        return _segment_matches(literal, other)
    if "[" in x or "[" in y:
        return True
    xs, ys = re.split(r"[*?]", x), re.split(r"[*?]", y)
    heads = xs[0].startswith(ys[0]) or ys[0].startswith(xs[0])
    tails = xs[-1].endswith(ys[-1]) or ys[-1].endswith(xs[-1])
    return heads and tails


def _globs_meet(a: list[str], b: list[str]) -> bool:
    """Whether some file path can match both glob segment lists."""
    if not a or not b:
        return all(seg == "**" for seg in a + b)
    if a[0] == "**":
        return _globs_meet(a[1:], b) or _globs_meet(a, b[1:])
    if b[0] == "**":
        return _globs_meet(a, b[1:]) or _globs_meet(a[1:], b)
    return _segments_meet(a[0], b[0]) and _globs_meet(a[1:], b[1:])


def _touch_entries_overlap(a: str, b: str) -> bool:
    a_pat, b_pat = _is_pattern(a), _is_pattern(b)
    if not a_pat and not b_pat:
        return _within(a, b) or _within(b, a)
    if a_pat and b_pat:
        return _globs_meet(a.split("/"), b.split("/"))
    pattern, literal = (a, b) if a_pat else (b, a)
    if literal in ("", "."):
        return True
    return _path_matches(literal.split("/"), pattern.split("/"),
                         prefix_ok=True)


def touches_overlap(a: list[str], b: list[str]) -> bool:
    """Whether two Touches lists can name the same file, judged on the
    entries themselves — files a task has not created yet expand to
    nothing, so the expanded path sets alone miss those conflicts."""
    na = [_norm_touch(e) for e in a or [] if (e or "").strip()]
    nb = [_norm_touch(e) for e in b or [] if (e or "").strip()]
    return any(_touch_entries_overlap(x, y) for x in na for y in nb)
