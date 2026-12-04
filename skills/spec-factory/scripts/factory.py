#!/usr/bin/env python3
"""factory.py — the deterministic engine of spec-factory.

Every decision in contracts/run.md is derived here from doc state under
specs/<name>/ — never from memory or a session log. This script is the
sole writer of task markers, runs/, and contract.lock.json; only the
session writes [x], Status, and Delivered; notes/ is append-only for
the builder (its own task id) and the session.

The ledger chain (`runs/ledger.jsonl`) is verified before every write:
while `ledger verify` fails, every writing verb exits 1 and writes
nothing.

Usage:
  factory.py next <spec>
  factory.py state <spec> [--json]
  factory.py wave plan <spec> [--json]
  factory.py wave claim <spec> --task T###
  factory.py wave done <spec> --task T### --digest F [--round N]
  factory.py wave reopen <spec> --task T###
  factory.py review plan <spec> [--explain]
  factory.py review diff <spec> [--base R]
  factory.py review record <spec> --attempt N --reviewer R --digest F
  factory.py review verdict <spec>
  factory.py review rework <spec> --attempt N [--override]
  factory.py review resolve <spec> --finding F-... --status rejected --why TEXT
  factory.py gate run <spec> [--json]
  factory.py gate rule <spec> --gate NAME --ruling TEXT
  factory.py validate record <spec> --digest F
  factory.py lock <spec> [--relock]
  factory.py payload <spec> --role ROLE [--task T###] [--attempt N]
  factory.py ledger verify <spec>

Exit:  0 = ok · 1 = malformed / not clean / gate red / broken ledger
       · 2 = usage · 3 = tools short / no review recorded
       · 4 = unknown spec/task/reviewer/gate, off-vocabulary, refused
"""
from __future__ import annotations

import argparse
import datetime
import errno
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check  # noqa: E402
import contract  # noqa: E402
import digest_schema  # noqa: E402
import docstate  # noqa: E402
import review_select  # noqa: E402

# The verdict vocabularies are the contract's; the engine spells them
# once, here.
INCOMPLETE, CLEAN, REWORK, STUCK, EXHAUSTED = contract.REVIEW_VERDICTS
APPROVE, ESCALATE_HUMAN, VALIDATOR_REWORK = contract.VALIDATE_VERDICTS


class FactoryError(Exception):
    """A refusal main() prints to stderr and exits with."""

    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code


# --- atomic IO & ledger -------------------------------------------------

def _utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


def _atomic_write(path: Path, text: str, newline: str | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        mode = path.stat().st_mode & 0o777
    except OSError:
        # mkstemp's 0600 would stick: a new file gets what a plain
        # open() gives it, so a tree shared by two users stays usable.
        umask = os.umask(0)
        os.umask(umask)
        mode = 0o666 & ~umask
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    try:
        os.chmod(tmp, mode)
        with os.fdopen(fd, "w", encoding="utf-8", newline=newline) as fh:
            fh.write(text)
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


if os.name == "nt":
    import msvcrt

    def _try_lock(fd: int) -> None:
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)

    def _unlock(fd: int) -> None:
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
else:
    import fcntl

    def _try_lock(fd: int) -> None:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _unlock(fd: int) -> None:
        fcntl.flock(fd, fcntl.LOCK_UN)


# Errnos that mean "another holder", not "this filesystem cannot lock".
_LOCK_CONTENDED = {errno.EAGAIN, errno.EWOULDBLOCK, errno.EACCES,
                   getattr(errno, "EDEADLOCK", errno.EDEADLK)}


def _acquire_write_lock(specdir: Path) -> int:
    """One writing verb per spec at a time: every write reads, then
    rewrites, the ledger and the records. The OS lock dies with its
    process, so a crashed writer never leaves a lock behind; the file
    itself is never removed, since a fresh inode would admit a second
    holder."""
    path = specdir / "runs" / contract.WRITE_LOCK_NAME
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(str(path), os.O_RDWR | os.O_CREAT, 0o644)
        except PermissionError:
            # Another user's lock file: a read-only handle locks as well.
            fd = os.open(str(path), os.O_RDONLY)
    except OSError as exc:
        raise FactoryError(f"refused: cannot open runs/"
                           f"{contract.WRITE_LOCK_NAME}: {exc.strerror}")
    deadline = time.monotonic() + contract.WRITE_LOCK_WAIT_S
    while True:
        try:
            _try_lock(fd)
        except OSError as exc:
            contended = exc.errno in _LOCK_CONTENDED
            if contended and time.monotonic() < deadline:
                time.sleep(0.2)
                continue
            os.close(fd)
            if not contended:
                raise FactoryError(f"refused: cannot lock runs/"
                                   f"{contract.WRITE_LOCK_NAME}: "
                                   f"{exc.strerror}")
            raise FactoryError(
                f"refused: another factory.py write still holds "
                f"runs/{contract.WRITE_LOCK_NAME} after "
                f"{contract.WRITE_LOCK_WAIT_S}s")
        return fd


def _release_write_lock(fd: int) -> None:
    try:
        _unlock(fd)
    finally:
        os.close(fd)


def _verify_ledger_or_stop(specdir: Path) -> bool:
    """Verify the ledger chain before any write; print the broken link
    and return False if invalid."""
    ledger = docstate.read_ledger(specdir)
    if ledger["valid"]:
        return True
    print(f"ledger broken: {ledger['problem']} — write refused",
          file=sys.stderr)
    return False


def _append_ledger(specdir: Path, kind: str, data: dict,
                   records: tuple[str, ...] = ()) -> None:
    """Append one chained row; `records` names the RECORD_FILES this
    write changed, whose sha256 the row then vouches for."""
    if records:
        data = {**data, "records": {
            name: docstate.file_sha(specdir / name) for name in records}}
    path = specdir / "runs" / "ledger.jsonl"
    ledger = docstate.read_ledger(specdir)
    prev = ledger["rows"][-1]["sha"] if ledger["rows"] else "genesis"
    row = {
        "ts": _utc_now(),
        "kind": kind,
        "spec": specdir.name,
        "data": data,
        "prev": prev,
    }
    row["sha"] = docstate.row_sha(row)
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if existing and not existing.endswith("\n"):
        existing += "\n"
    _atomic_write(path, existing + docstate.canonical_json(row) + "\n")


def _archive_digest(specdir: Path, src: Path, text: str,
                    default_name: str) -> None:
    """Keep a verbatim copy of every recorded digest under runs/digests/
    unless the caller already pointed at a file inside runs/digests/."""
    digests_dir = (specdir / "runs" / "digests").resolve()
    try:
        src.resolve().relative_to(digests_dir)
        return
    except ValueError:
        pass
    _atomic_write(digests_dir / default_name, text)


def _sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _spec_or_exit(name: str) -> Path:
    specdir = docstate.find_spec(name)
    if specdir is None:
        print(f"unknown spec: {name}", file=sys.stderr)
        sys.exit(4)
    return specdir


def _read_digest_file(path_str: str) -> tuple[Path, str]:
    p = Path(path_str)
    try:
        return p, p.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"cannot read digest {path_str}: {exc.strerror}",
              file=sys.stderr)
        sys.exit(2)


# --- task marker editing ------------------------------------------------

def _task_by_id(tasks: dict, tid: str) -> dict | None:
    for entry in tasks.get("entries") or []:
        if entry.get("id") == tid:
            return entry
    return None


def _strip_marker(line: str, token: str) -> str:
    return re.sub(r"[ \t]*" + re.escape(token), "", line)


def _add_marker(line: str, token: str) -> str:
    """Insert `token` after the task id (and any markers already sitting
    right after it) if it is not already on the line."""
    if token in line:
        return line
    m = re.match(
        r"^(- \[[ x]\]\s+T\d{3}(?:[ \t]+\((?:in-progress|implemented|"
        r"blocked|fix \d+/\d+|fixed \d+/\d+)\))*)(.*)$", line)
    if m:
        return f"{m.group(1)} {token}{m.group(2)}"
    return f"{line} {token}"


def _rewrite_holder_lines(tasks: dict, updates: dict[int, str]) -> None:
    if not updates:
        return
    raw = tasks["path"].read_bytes()
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        # The readers decode leniently; a rewrite would replace the
        # offending bytes with U+FFFD and destroy them.
        raise FactoryError(
            f"refused: {tasks['path'].name} holds a byte that is not "
            f"UTF-8 at offset {exc.start} — repair it by hand; the "
            "engine never rewrites what it cannot decode") from exc
    trailing_nl = tasks["text"].endswith("\n")
    lines = tasks["text"].splitlines()
    for idx, new_line in updates.items():
        lines[idx] = new_line
    out = "\n".join(lines) + ("\n" if trailing_nl else "")
    crlf = b"\r\n" in raw
    _atomic_write(tasks["path"], out, newline="\r\n" if crlf else None)


# --- wave planning ------------------------------------------------------

def _task_sort_key(entry: dict) -> tuple[int, str]:
    tid = entry.get("id") or ""
    m = re.match(r"T(\d+)$", tid)
    return (int(m.group(1)) if m else 999999, tid)


def _dep_satisfied(entry: dict | None) -> bool:
    if entry is None:
        return False
    if entry["done"] or entry["struck"]:
        return True
    return (entry["implemented"] and entry["open_round"] is None
            and not entry["blocked"] and not entry["in_progress"])


def compute_wave_plan(specdir: Path) -> dict:
    tasks = docstate.read_tasks(specdir)
    if not tasks.get("exists"):
        return {"admitted": [], "deferred": [], "blocked": []}
    entries = tasks["entries"]
    by_id = {e["id"]: e for e in entries if e.get("id")}
    repo = docstate.find_repo_root(specdir)

    blocked: list[str] = []
    candidates: list[dict] = []
    running: list[dict] = []
    for entry in sorted(entries, key=_task_sort_key):
        tid = entry.get("id")
        if not tid or entry["struck"] or entry["done"]:
            continue
        if entry["blocked"]:
            blocked.append(tid)
            continue
        if entry["in_progress"]:
            running.append(entry)
            continue
        if not entry["has_marker"] or entry["open_round"] is not None:
            candidates.append(entry)

    admitted: list[str] = []
    occupied = [(e["id"], docstate.expand_touches(repo, e["touches"]),
                 e["touches"]) for e in running]
    deferred: list[dict] = []

    for entry in candidates:
        tid = entry["id"]
        waiting = next((d for d in entry["after"]
                        if not _dep_satisfied(by_id.get(d))), None)
        if waiting is not None:
            deferred.append({"task": tid, "reason": f"after {waiting}"})
            continue
        if len(occupied) >= contract.WAVE_WIDTH:
            deferred.append({"task": tid, "reason": "wave full"})
            continue
        paths = docstate.expand_touches(repo, entry["touches"])
        overlap = next(
            (other_id for other_id, other_paths, other_touches in occupied
             if paths & other_paths
             or docstate.touches_overlap(entry["touches"], other_touches)),
            None)
        if overlap is not None:
            deferred.append({"task": tid, "reason": f"overlaps {overlap}"})
            continue
        admitted.append(tid)
        occupied.append((tid, paths, entry["touches"]))

    return {"admitted": admitted, "deferred": deferred, "blocked": blocked}


# --- review state & diff helpers ----------------------------------------

def _review_data_raw(specdir: Path) -> dict:
    path = specdir / "runs" / "review.json"
    if not path.is_file():
        return {"attempts": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except ValueError:
        data = None
    if isinstance(data, dict) and isinstance(data.get("attempts"), list):
        return data
    raise FactoryError("runs/review.json is unreadable — the ledger keeps "
                       "only its sha256, so the file must be repaired by "
                       "hand before the line can go on")


def _open_blocks_in(attempt_obj: dict) -> list[dict]:
    out = []
    for rev in (attempt_obj.get("reviewers") or {}).values():
        for f in rev.get("findings") or []:
            if f.get("level") == "BLOCK" \
                    and f.get("status", "open") == "open":
                out.append(f)
    return out


def _selected_panel(specdir: Path) -> list[tuple[str, str]]:
    spec = docstate.read_spec(specdir)
    surfaces = spec.get("surfaces") if spec.get("exists") else []
    risk = spec.get("risk") if spec.get("exists") else None
    return review_select.select_reviewers(
        surfaces, risk, _changed_paths_for_plan(specdir))


def compute_review_verdict(specdir: Path) -> tuple[str | None, str]:
    """(verdict, reason) — verdict is None when no review is recorded."""
    data = _review_data_raw(specdir)
    attempts = sorted(data.get("attempts") or [],
                      key=lambda a: a.get("attempt", 0))
    if not attempts:
        return None, "no review recorded"
    awaiting = data.get("awaiting_attempt")
    latest = attempts[-1]
    n = int(latest.get("attempt", 0))
    if awaiting is not None and int(awaiting) > n:
        return REWORK, (f"rework opened by the validator — ready for "
                        f"review attempt {int(awaiting)}")

    recorded = set((latest.get("reviewers") or {}).keys())
    missing = [r for r, _why in _selected_panel(specdir) if r not in recorded]
    if missing:
        return INCOMPLETE, (f"attempt {n}: no digest from "
                            f"{', '.join(missing)}")

    open_blocks = _open_blocks_in(latest)
    if not open_blocks:
        return CLEAN, f"attempt {n}: 0 open BLOCK findings"

    prev = next((a for a in attempts if int(a.get("attempt", 0)) == n - 1),
                None)
    if prev is not None:
        prev_sigs = {f["signature"] for f in _open_blocks_in(prev)}
        curr_sigs = {f["signature"] for f in open_blocks}
        repeated = sorted(curr_sigs & prev_sigs)
        if repeated:
            return STUCK, (f"BLOCK signature {repeated[0]} repeated "
                           f"from attempt {n - 1}")

    if n >= contract.MAX_ATTEMPTS:
        return EXHAUSTED, (f"{len(open_blocks)} open BLOCK(s) at "
                           f"attempt {n}/{contract.MAX_ATTEMPTS}")

    if latest.get("rework"):
        return REWORK, (f"round {n} sent back and built — ready for "
                        f"review attempt {n + 1}")
    return REWORK, (f"{len(open_blocks)} open BLOCK(s) in round {n} — "
                    f"run review rework --attempt {n}")


def _spec_exclude_rel(repo: Path, specdir: Path) -> str | None:
    try:
        return specdir.resolve().relative_to(repo.resolve()).as_posix()
    except ValueError:
        return None


def _is_factory_bookkeeping(rel_path: str, spec_rel: str | None) -> bool:
    if not spec_rel:
        return False
    norm = Path(rel_path).as_posix()
    return norm == spec_rel or norm.startswith(f"{spec_rel}/")


def _git_changed_and_diff(specdir: Path, base_override: str | None
                          ) -> tuple[str | None, list[str], str]:
    """(skip_reason, changed_paths, patch_text). skip_reason is None on
    success."""
    repo = docstate.find_repo_root(specdir)
    if repo is None:
        return "not a git repo", [], ""
    lock = docstate.read_contract(specdir)["lock"]
    base = base_override or lock.get("base")
    if not base:
        return "base unresolvable", [], ""
    chk = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--verify", f"{base}^{{commit}}"],
        capture_output=True, text=True, errors="replace")
    if chk.returncode != 0:
        return "base unresolvable", [], ""

    spec_rel = _spec_exclude_rel(repo, specdir)
    pathspecs = ["--", "."]
    if spec_rel:
        pathspecs.append(f":(exclude){spec_rel}")

    def git(*argv: str) -> str:
        res = subprocess.run(
            ["git", "-C", str(repo), "-c", "core.quotePath=false", *argv],
            capture_output=True, text=True, errors="replace")
        if res.returncode != 0:
            raise FactoryError(f"git {argv[0]} failed (exit "
                               f"{res.returncode}): {res.stderr.strip()}")
        return res.stdout

    patch = git("diff", base, *pathspecs)
    names = git("diff", "--name-only", "-z", base, *pathspecs)
    untracked = git("ls-files", "-z", "--others", "--exclude-standard")

    tracked_paths = [p for p in names.split("\0")
                     if p and not _is_factory_bookkeeping(p, spec_rel)]
    untracked_paths = [p for p in untracked.split("\0")
                       if p and not _is_factory_bookkeeping(p, spec_rel)]

    patch_parts = []
    if patch:
        patch_parts.append(patch.rstrip("\n") + "\n")
    for rel in sorted(untracked_paths):
        full = repo / rel
        if not full.is_file():
            continue
        body = full.read_text(encoding="utf-8", errors="replace")
        patch_parts.append(
            f"=== untracked: {rel} ===\n"
            + body.rstrip("\n") + "\n")

    all_paths = sorted(set(tracked_paths) | set(untracked_paths))
    return None, all_paths, "".join(patch_parts)


def _changed_paths_for_plan(specdir: Path) -> list[str]:
    paths_file = specdir / "runs" / "review" / "paths.txt"
    if paths_file.is_file():
        return [line.strip()
                for line in paths_file.read_text(
                    encoding="utf-8", errors="replace").splitlines()
                if line.strip()]
    skip, paths, _ = _git_changed_and_diff(specdir, None)
    return [] if skip else paths


# --- gate state from ledger ---------------------------------------------

# A ruling covers the skip it was given for: a later run keeps it only
# while the gate skips for the same reason (same detail).
def _gate_rulings(specdir: Path) -> dict[tuple[str, str], str]:
    ledger = docstate.read_ledger(specdir)
    rulings: dict[tuple[str, str], str] = {}
    for row in ledger["rows"]:
        data = row.get("data", {})
        if row.get("kind") == "gate" and data.get("action") == "rule" \
                and data.get("gate") and data.get("detail") is not None:
            rulings[(data["gate"], data["detail"])] = data.get("ruling", "")
    return rulings


# Build or review work after a run means the gates never saw that code.
_GATE_STALE_KINDS = ("wave", "review", "lock")


def _latest_gate_run(specdir: Path) -> dict | None:
    """Latest `gate run` table from the ledger, with the rulings that
    cover its SKIPPED rows applied; None when no run postdates the last
    build, review, or lock row."""
    ledger = docstate.read_ledger(specdir)
    latest = None
    for row in ledger["rows"]:
        if row.get("kind") == "gate" \
                and row.get("data", {}).get("action") == "run":
            latest = row["data"]
        elif row.get("kind") in _GATE_STALE_KINDS:
            latest = None
    if latest is None:
        return None
    rulings = _gate_rulings(specdir)
    gates = []
    for g in latest.get("gates") or []:
        row = dict(g)
        ruling = rulings.get((row.get("gate"), row.get("detail")))
        if row.get("status") == "SKIPPED" and ruling is not None:
            row["status"] = "RULED"
            row["detail"] = f"ruled: {ruling}"
        gates.append(row)
    green = all(r["status"] in ("PASS", "RULED") for r in gates)
    return {"green": green, "gates": gates}


# --- station state derivation -------------------------------------------

def compute_stations(specdir: Path) -> dict[str, dict[str, str]]:
    """Derive every station's {"state", "reason"} from disk state."""
    out: dict[str, dict[str, str]] = {}

    # 1. discover
    intent = docstate.read_intent(specdir)
    disc_ok, disc_why = docstate.discover_state(intent)
    if disc_ok:
        out["discover"] = {"state": "done", "reason": disc_why}
    else:
        out["discover"] = {"state": "AWAITING HUMAN (grill)",
                           "reason": disc_why}

    # 2. spec
    spec = docstate.read_spec(specdir)
    cstate = docstate.read_contract(specdir)
    lock = cstate["lock"]
    if spec.get("exists") and spec.get("status") in ("approved", "done"):
        if not lock.get("exists"):
            out["spec"] = {"state": "READY",
                           "reason": "Status is approved but "
                                     "contract.lock.json is missing — run lock"}
        elif lock.get("parse_error") \
                or lock.get("fingerprint") != cstate["current"]:
            out["spec"] = {"state": "blocked",
                           "reason": "contract drift since approval"}
        else:
            out["spec"] = {"state": "done",
                           "reason": f"Status: {spec['status']} and lock "
                                     "verified"}
    elif out["discover"]["state"] != "done":
        out["spec"] = {"state": "blocked", "reason": "waiting on discover"}
    elif not spec.get("exists"):
        out["spec"] = {"state": "READY", "reason": "spec.md missing"}
    elif spec.get("status") == "draft":
        probs = check.contract_problems(specdir, lock_drift=True)
        if not probs:
            out["spec"] = {"state": "AWAITING HUMAN (confirm spec)",
                           "reason": "Status: draft and contract check green"}
        else:
            out["spec"] = {"state": "READY",
                           "reason": f"{probs[0]['section']}: "
                                     f"{probs[0]['message']}"}
    else:
        out["spec"] = {"state": "READY",
                       "reason": f"spec.md Status `{spec.get('status')}` "
                                 "needs repair"}

    # 3. build
    tasks = docstate.read_tasks(specdir)
    if out["spec"]["state"] != "done":
        out["build"] = {"state": "blocked", "reason": "waiting on spec"}
    elif not tasks.get("exists") or not tasks.get("entries"):
        out["build"] = {"state": "blocked", "reason": "no tasks defined"}
    else:
        entries = tasks["entries"]
        all_done = all(
            e["done"] or e["struck"] or (
                e["implemented"] and e["open_round"] is None
                and not e["in_progress"] and not e["blocked"])
            for e in entries)
        blocked_ids = [e["id"] for e in entries
                       if e.get("id") and not e["struck"]
                       and not e["done"] and e["blocked"]]
        inprog_ids = [e["id"] for e in entries
                      if e.get("id") and not e["struck"]
                      and not e["done"] and e["in_progress"]]
        if all_done:
            out["build"] = {"state": "done",
                            "reason": "all tasks implemented"}
        elif blocked_ids:
            names = ", ".join(blocked_ids)
            out["build"] = {"state": f"AWAITING HUMAN (blocked {names})",
                            "reason": f"task(s) blocked: {names}"}
        else:
            plan = compute_wave_plan(specdir)
            if plan["admitted"]:
                out["build"] = {
                    "state": "READY",
                    "reason": f"{len(plan['admitted'])} task(s) ready: "
                              + ", ".join(plan["admitted"]),
                }
            elif inprog_ids:
                names = ", ".join(inprog_ids)
                out["build"] = {
                    "state": f"AWAITING HUMAN (in-progress {names})",
                    "reason": f"task(s) in-progress with no wave "
                              f"candidates: {names}",
                }
            else:
                out["build"] = {"state": "blocked",
                                "reason": "no tasks admitted by wave plan"}

    # 4. review
    verdict, vwhy = compute_review_verdict(specdir)
    if out["build"]["state"] != "done":
        out["review"] = {"state": "blocked", "reason": "waiting on build"}
    elif verdict is None:
        out["review"] = {"state": "READY", "reason": "no review recorded"}
    elif verdict == CLEAN:
        out["review"] = {"state": "done", "reason": vwhy}
    elif verdict in (REWORK, INCOMPLETE):
        out["review"] = {"state": "READY", "reason": vwhy}
    else:
        out["review"] = {"state": f"AWAITING HUMAN (review {verdict})",
                         "reason": vwhy}

    # 5. validate
    val = docstate.read_validate(specdir)
    if val.get("parse_error"):
        raise FactoryError(f"runs/{val['parse_error']}")
    latest_gates = _latest_gate_run(specdir)
    if tasks.get("exists") and tasks.get("delivered"):
        out["validate"] = {
            "state": "done",
            "reason": f"Delivered: commit @ {tasks['delivered']}",
        }
    elif out["review"]["state"] != "done":
        out["validate"] = {"state": "blocked", "reason": "waiting on review"}
    else:
        skipped = (next((g["gate"] for g in latest_gates["gates"]
                         if g["status"] == "SKIPPED"), None)
                   if latest_gates else None)
        failed = (next((g["gate"] for g in latest_gates["gates"]
                        if g["status"] == "FAIL"), None)
                  if latest_gates else None)
        if skipped is not None:
            out["validate"] = {
                "state": f"AWAITING HUMAN (gate {skipped} skipped)",
                "reason": f"gate `{skipped}` is SKIPPED and unruled",
            }
        elif not val.get("exists") or val.get("verdict") is None:
            out["validate"] = {"state": "READY",
                               "reason": "no validator verdict recorded"}
        elif val["verdict"] == APPROVE:
            if latest_gates and latest_gates["green"]:
                out["validate"] = {
                    "state": "AWAITING HUMAN (commit)",
                    "reason": "validator approved and gates green",
                }
            elif failed is not None:
                out["validate"] = {"state": "blocked",
                                   "reason": f"gate `{failed}` failed"}
            else:
                out["validate"] = {
                    "state": "READY",
                    "reason": "validator approved — run gate run",
                }
        elif val["verdict"] == ESCALATE_HUMAN:
            reasons = val.get("reasons") or "unspecified"
            out["validate"] = {
                "state": f"AWAITING HUMAN (validator escalated: {reasons})",
                "reason": reasons,
            }
        elif val["verdict"] == VALIDATOR_REWORK:
            attempts = _review_data_raw(specdir).get("attempts") or []
            last_n = max((int(a.get("attempt", 0)) for a in attempts),
                         default=0)
            if last_n >= contract.MAX_ATTEMPTS:
                out["validate"] = {
                    "state": "AWAITING HUMAN (exhausted)",
                    "reason": "validator requested REWORK past MAX_ATTEMPTS",
                }
            else:
                out["validate"] = {
                    "state": "READY",
                    "reason": f"validator returned REWORK — run review "
                              f"rework --attempt {last_n + 1}",
                }
        else:
            out["validate"] = {
                "state": "READY",
                "reason": f"unknown validator verdict `{val['verdict']}`",
            }

    return out


# --- verb handlers ------------------------------------------------------

def cmd_next(args) -> int:
    specdir = _spec_or_exit(args.spec)
    stations = compute_stations(specdir)
    for name in contract.STATIONS:
        info = stations[name]
        if info["state"] != "done":
            print(f"NEXT: {name} \u2014 {info['state']} \u2014 "
                  f"{info['reason']}")
            return 0
    print("NEXT: done \u2014 done \u2014 all stations complete")
    return 0


def cmd_state(args) -> int:
    specdir = _spec_or_exit(args.spec)
    stations = compute_stations(specdir)
    if args.json:
        print(json.dumps({"spec": specdir.name, "stations": stations}))
        return 0
    for name in contract.STATIONS:
        info = stations[name]
        print(f"{name}: {info['state']} \u2014 {info['reason']}")
    return 0


def cmd_wave_plan(args) -> int:
    specdir = _spec_or_exit(args.spec)
    plan = compute_wave_plan(specdir)
    if args.json:
        print(json.dumps(plan))
        return 0
    for tid in plan["admitted"]:
        print(tid)
    for item in plan["deferred"]:
        print(f"deferred: {item['task']} ({item['reason']})")
    for tid in plan["blocked"]:
        print(f"blocked: {tid}")
    return 0


def cmd_wave_claim(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if not _verify_ledger_or_stop(specdir):
        return 1
    tasks = docstate.read_tasks(specdir)
    entry = _task_by_id(tasks, args.task) if tasks.get("exists") else None
    if entry is None:
        print(f"unknown task: {args.task}", file=sys.stderr)
        return 4
    if entry["struck"] or entry["done"] or entry["in_progress"] \
            or entry["blocked"] \
            or (entry["implemented"] and entry["open_round"] is None):
        print(f"refused: {args.task} cannot be claimed in its current state",
              file=sys.stderr)
        return 4
    new_line = _add_marker(entry["first_line"], docstate.MARKER_IN_PROGRESS)
    _rewrite_holder_lines(tasks, {entry["line"]: new_line})
    _append_ledger(specdir, "wave",
                   {"action": "claim", "task": args.task})
    print(f"claimed {args.task}")
    return 0


def cmd_wave_done(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if not _verify_ledger_or_stop(specdir):
        return 1
    tasks = docstate.read_tasks(specdir)
    entry = _task_by_id(tasks, args.task) if tasks.get("exists") else None
    if entry is None:
        print(f"unknown task: {args.task}", file=sys.stderr)
        return 4
    if entry["struck"] or entry["done"]:
        print(f"refused: {args.task} is already struck or ticked",
              file=sys.stderr)
        return 4
    if args.round is not None and args.round < 1:
        print("--round must be >= 1", file=sys.stderr)
        return 2

    src, text = _read_digest_file(args.digest)
    problems = digest_schema.validate("builder", None, text)
    if problems:
        print("\n".join(f"malformed: {p}" for p in problems))
        return 1
    reported = digest_schema.tools_report(text)
    missing = digest_schema.tools_missing("builder", reported)
    if missing:
        print(digest_schema.tools_refusal("builder", reported, missing))
        return 3
    fields = digest_schema.parse("builder", None, text)
    assert fields is not None
    if fields["task"] != args.task:
        print(f"malformed: digest task `{fields['task']}` does not match "
              f"`--task {args.task}`")
        return 1

    suffix = f"-round-{args.round}" if args.round is not None else ""
    _archive_digest(specdir, src, text, f"builder-{args.task}{suffix}.md")

    line = _strip_marker(entry["first_line"], docstate.MARKER_IN_PROGRESS)
    line = _strip_marker(line, docstate.MARKER_BLOCKED)
    if fields["status"].startswith("blocked:"):
        line = _add_marker(line, docstate.MARKER_BLOCKED)
    else:
        line = _add_marker(line, docstate.MARKER_IMPLEMENTED)
        if args.round is not None:
            line = _add_marker(
                line, f"(fixed {args.round}/{contract.MAX_ATTEMPTS})")
    _rewrite_holder_lines(tasks, {entry["line"]: line})
    _append_ledger(specdir, "wave", {
        "action": "done",
        "task": args.task,
        "status": fields["status"],
        "round": args.round,
        "deviation": fields["deviation"],
        "digest_sha": _sha_text(text),
    })
    print(f"done {args.task}: {fields['status']}")
    return 0


def cmd_wave_reopen(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if not _verify_ledger_or_stop(specdir):
        return 1
    tasks = docstate.read_tasks(specdir)
    entry = _task_by_id(tasks, args.task) if tasks.get("exists") else None
    if entry is None:
        print(f"unknown task: {args.task}", file=sys.stderr)
        return 4
    if entry["struck"] or entry["done"]:
        print(f"refused: {args.task} is struck or ticked", file=sys.stderr)
        return 4
    line = _strip_marker(entry["first_line"], docstate.MARKER_IN_PROGRESS)
    line = _strip_marker(line, docstate.MARKER_BLOCKED)
    _rewrite_holder_lines(tasks, {entry["line"]: line})
    _append_ledger(specdir, "wave",
                   {"action": "reopen", "task": args.task})
    print(f"reopened {args.task}")
    return 0


def cmd_review_plan(args) -> int:
    specdir = _spec_or_exit(args.spec)
    for reviewer, reason in _selected_panel(specdir):
        if args.explain:
            print(f"{reviewer} \u2014 {reason}")
        else:
            print(reviewer)
    return 0


def cmd_review_diff(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if not _verify_ledger_or_stop(specdir):
        return 1
    skip, paths, patch = _git_changed_and_diff(specdir, args.base)
    if skip is not None:
        print(f"SKIPPED ({skip})")
        return 0
    review_dir = specdir / "runs" / "review"
    _atomic_write(review_dir / "diff.patch", patch)
    _atomic_write(review_dir / "paths.txt",
                  "\n".join(paths) + ("\n" if paths else ""))
    print(f"wrote runs/review/diff.patch ({len(paths)} path(s))")
    return 0


def cmd_review_record(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if args.reviewer not in contract.REVIEWERS:
        print(f"unknown reviewer: {args.reviewer}", file=sys.stderr)
        return 4
    if args.attempt < 1:
        print("--attempt must be >= 1", file=sys.stderr)
        return 2
    if not _verify_ledger_or_stop(specdir):
        return 1
    src, text = _read_digest_file(args.digest)
    problems = digest_schema.validate("reviewer", args.reviewer, text)
    if problems:
        print("\n".join(f"malformed: {p}" for p in problems))
        return 1
    reported = digest_schema.tools_report(text)
    missing = digest_schema.tools_missing("reviewer", reported)
    if missing:
        print(digest_schema.tools_refusal("reviewer", reported, missing))
        return 3
    fields = digest_schema.parse("reviewer", args.reviewer, text)
    assert fields is not None

    _archive_digest(specdir, src, text,
                    f"reviewer-{args.reviewer}-attempt-{args.attempt}.md")

    findings = []
    for f in digest_schema.parse_findings(text, args.reviewer):
        sig = hashlib.sha256(
            f"{f['path']}:{f['rule']}".encode("utf-8")).hexdigest()[:16]
        findings.append({
            **f,
            "reviewer": args.reviewer,
            "signature": sig,
            "status": "open",
            "why": None,
        })

    data = _review_data_raw(specdir)
    attempts = data.setdefault("attempts", [])
    att = next((a for a in attempts if int(a.get("attempt", 0))
                == args.attempt), None)
    if att is None:
        att = {"attempt": args.attempt, "reviewers": {}}
        attempts.append(att)
        attempts.sort(key=lambda a: int(a.get("attempt", 0)))
    counts = {lvl: int(fields[lvl]) for lvl in ("BLOCK", "WARN", "NIT")}
    att.setdefault("reviewers", {})[args.reviewer] = {
        "recorded": _utc_now(),
        "counts": counts,
        "findings": findings,
    }
    if data.get("awaiting_attempt") is not None \
            and args.attempt >= int(data["awaiting_attempt"]):
        data.pop("awaiting_attempt", None)

    _atomic_write(specdir / "runs" / "review.json",
                  json.dumps(data, indent=2) + "\n")
    _append_ledger(specdir, "review", {
        "action": "record",
        "attempt": args.attempt,
        "reviewer": args.reviewer,
        "counts": counts,
        "digest_sha": _sha_text(text),
    }, records=("runs/review.json",))
    print(f"recorded {args.reviewer} attempt {args.attempt}: "
          f"BLOCK {counts['BLOCK']} WARN {counts['WARN']} "
          f"NIT {counts['NIT']}")
    return 0


def cmd_review_verdict(args) -> int:
    specdir = _spec_or_exit(args.spec)
    verdict, _why = compute_review_verdict(specdir)
    if verdict is None:
        print("none recorded")
        return 3
    print(verdict)
    return 0 if verdict == CLEAN else 1


def cmd_review_rework(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if args.attempt < 1:
        print("--attempt must be >= 1", file=sys.stderr)
        return 2
    if not _verify_ledger_or_stop(specdir):
        return 1
    tasks = docstate.read_tasks(specdir)
    if not tasks.get("exists") or not tasks.get("entries"):
        print("no tasks defined", file=sys.stderr)
        return 4

    data = _review_data_raw(specdir)
    att = next((a for a in data.get("attempts") or []
                if int(a.get("attempt", 0)) == args.attempt), None)
    open_blocks = _open_blocks_in(att) if att else []

    # Next review attempt this rework leads into: N+1 when attempt N
    # had open BLOCKs; N when validator REWORK opened attempt N ahead of
    # recording it.
    next_attempt = args.attempt + 1 if open_blocks else args.attempt
    if next_attempt > contract.MAX_ATTEMPTS and not args.override:
        print(f"refused: rework attempt {args.attempt} exceeds "
              f"MAX_ATTEMPTS ({contract.MAX_ATTEMPTS}) — pass --override "
              "only on explicit user approval", file=sys.stderr)
        return 4

    repo = docstate.find_repo_root(specdir)
    unstruck = [e for e in tasks["entries"]
                if e.get("id") and not e["struck"]]
    task_paths = {e["id"]: docstate.expand_touches(repo, e["touches"])
                  for e in unstruck}
    task_touches = {e["id"]: e["touches"] for e in unstruck}

    target_ids: set[str] = set()
    if open_blocks:
        for blk in open_blocks:
            bpath = Path(blk["path"]).as_posix()
            owners = [tid for tid, pset in task_paths.items()
                      if bpath in pset or docstate.touches_overlap(
                          task_touches[tid], [bpath])]
            if owners:
                target_ids.update(owners)
            else:
                target_ids.update(task_paths.keys())
    else:
        target_ids.update(task_paths.keys())

    targets = [e for e in unstruck if e["id"] in target_ids]
    ordered = sorted(target_ids)
    named = ", ".join(ordered)
    if not targets:
        print("refused: no unstruck task to open a fix round on",
              file=sys.stderr)
        return 4

    def _round_markers(e: dict) -> tuple[set[int], set[int]]:
        """(open, closed) round numbers on the entry's first line."""
        opens = {int(n) for n in docstate.FIX_OPEN.findall(e["first_line"])}
        closed = {int(n) for n in docstate.FIX_CLOSED.findall(
            e["first_line"])}
        return opens, closed

    marker_rounds = {e["id"]: _round_markers(e) for e in targets}
    open_ids = sorted(tid for tid, (opens, closed)
                      in marker_rounds.items()
                      if args.attempt in opens - closed)
    if open_ids:
        print(f"refused: fix round {args.attempt}/"
              f"{contract.MAX_ATTEMPTS} is already open on: "
              + ", ".join(open_ids),
              file=sys.stderr)
        return 4

    # A round number any target carries is never reused: the one a
    # validator REWORK opened as attempt N sits closed on the line when
    # N's own BLOCK arrives, and that BLOCK still needs a builder.
    round_no = args.attempt
    while any(round_no in opens | closed
              for opens, closed in marker_rounds.values()):
        round_no += 1

    marker = f"(fix {round_no}/{contract.MAX_ATTEMPTS})"
    updates: dict[int, str] = {}
    for e in targets:
        updates[e["line"]] = _add_marker(e["first_line"], marker)
    _rewrite_holder_lines(tasks, updates)

    # Clear any prior validate.json (a rework supersedes it); mark
    # awaiting_attempt when validator REWORK opened a fresh attempt,
    # else mark the recorded round as sent back.
    val_path = specdir / "runs" / "validate.json"
    if val_path.is_file():
        val_path.unlink()
    if att is None:
        data["awaiting_attempt"] = args.attempt
    else:
        att["rework"] = True
    _atomic_write(specdir / "runs" / "review.json",
                  json.dumps(data, indent=2) + "\n")

    _append_ledger(specdir, "review", {
        "action": "rework",
        "attempt": args.attempt,
        "round": round_no,
        "tasks": ordered,
        "override": bool(args.override),
    }, records=("runs/review.json", "runs/validate.json"))
    print(f"opened fix round {round_no}/{contract.MAX_ATTEMPTS} on: "
          + named)
    return 0


def cmd_review_resolve(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if args.status != "rejected":
        print(f"off-vocabulary --status `{args.status}` (expected rejected)",
              file=sys.stderr)
        return 4
    if not (args.why or "").strip():
        print("--why must be non-empty", file=sys.stderr)
        return 2
    if not _verify_ledger_or_stop(specdir):
        return 1

    data = _review_data_raw(specdir)
    attempts = sorted(data.get("attempts") or [],
                      key=lambda a: int(a.get("attempt", 0)), reverse=True)
    matched = None
    for att in attempts:
        for rev in (att.get("reviewers") or {}).values():
            for f in rev.get("findings") or []:
                if f.get("id") == args.finding:
                    matched = f
                    break
            if matched is not None:
                break
        if matched is not None:
            break
    if matched is None:
        print(f"unknown finding: {args.finding}", file=sys.stderr)
        return 4

    matched["status"] = args.status
    matched["why"] = args.why.strip()
    _atomic_write(specdir / "runs" / "review.json",
                  json.dumps(data, indent=2) + "\n")
    _append_ledger(specdir, "review", {
        "action": "resolve",
        "finding": args.finding,
        "status": args.status,
        "why": args.why.strip(),
    }, records=("runs/review.json",))
    print(f"resolved {args.finding}: {args.status}")
    return 0


def _run_gate_command(cmd: str, cwd: Path) -> int | None:
    """The command's exit code, or None when it outran the timeout."""
    try:
        return subprocess.run(cmd, shell=True, cwd=str(cwd),
                              capture_output=True, text=True,
                              errors="replace",
                              timeout=contract.GATE_COMMAND_TIMEOUT_S
                              ).returncode
    except subprocess.TimeoutExpired:
        return None


def _exit_words(rc: int | None) -> str:
    if rc is None:
        return f"timed out after {contract.GATE_COMMAND_TIMEOUT_S}s"
    return f"exited {rc}"


def cmd_gate_run(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if not _verify_ledger_or_stop(specdir):
        return 1

    repo = docstate.find_repo_root(specdir)
    cwd = repo or specdir.parent
    rulings = _gate_rulings(specdir)
    rows: list[dict] = []

    def add_row(gate: str, status: str, detail: str) -> None:
        ruling = rulings.get((gate, detail))
        if status == "SKIPPED" and ruling is not None:
            rows.append({"gate": gate, "status": "RULED",
                         "detail": f"ruled: {ruling}"})
        else:
            rows.append({"gate": gate, "status": status, "detail": detail})

    # 1. contract
    probs = check.intent_problems(specdir) + check.contract_problems(
        specdir, lock_drift=False)
    if not probs:
        add_row("contract", "PASS", "check.py green")
    else:
        add_row("contract", "FAIL",
                f"{probs[0]['section']}: {probs[0]['message']}")

    # 2. lock
    cstate = docstate.read_contract(specdir)
    lock = cstate["lock"]
    if not lock.get("exists"):
        add_row("lock", "FAIL", "contract.lock.json missing")
    elif lock.get("parse_error") \
            or lock.get("fingerprint") != cstate["current"]:
        add_row("lock", "FAIL", "contract drift since approval")
    else:
        add_row("lock", "PASS", "fingerprint matches lock")

    # 3. checks
    spec = docstate.read_spec(specdir)
    cmd, skip_why = docstate.checks_command(
        spec.get("checks") if spec.get("exists") else None)
    if cmd is None and skip_why is None:
        add_row("checks", "FAIL", "**Checks** header missing")
    elif skip_why is not None:
        add_row("checks", "SKIPPED", f"none \u2014 {skip_why}")
    else:
        rc = _run_gate_command(cmd, cwd)
        if rc == 0:
            add_row("checks", "PASS", cmd)
        else:
            add_row("checks", "FAIL", f"`{cmd}` {_exit_words(rc)}")

    # 4. proofs
    tests = docstate.read_tests(specdir)
    tcs = tests.get("entries") or [] if tests.get("exists") else []
    if not tcs:
        add_row("proofs", "PASS", "no test cases")
    else:
        failed_tcs: list[str] = []
        manual_tcs: list[str] = []
        passed = 0
        for tc in tcs:
            if tc["manual"]:
                manual_tcs.append(tc["id"])
                continue
            if not tc["proof"]:
                failed_tcs.append(f"{tc['id']} (no Proof)")
                continue
            rc = _run_gate_command(tc["proof"], cwd)
            if rc == 0:
                passed += 1
            else:
                failed_tcs.append(f"{tc['id']} ({_exit_words(rc)})")
        if failed_tcs:
            add_row("proofs", "FAIL", ", ".join(failed_tcs))
        elif manual_tcs:
            add_row("proofs", "SKIPPED",
                    f"MANUAL: {', '.join(manual_tcs)}")
        else:
            add_row("proofs", "PASS", f"{passed}/{len(tcs)} passed")

    green = all(r["status"] in ("PASS", "RULED") for r in rows)
    _append_ledger(specdir, "gate", {
        "action": "run",
        "green": green,
        "gates": rows,
    })

    if args.json:
        print(json.dumps({"green": green, "gates": rows}))
    else:
        for r in rows:
            print(f"{r['gate']}: {r['status']} \u2014 {r['detail']}")
    return 0 if green else 1


def cmd_gate_rule(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if args.gate not in contract.GATES:
        print(f"unknown gate: {args.gate}", file=sys.stderr)
        return 4
    if not (args.ruling or "").strip():
        print("--ruling must be non-empty", file=sys.stderr)
        return 2
    if args.gate in ("contract", "lock"):
        print(f"refused: gate `{args.gate}` is never skippable or rulable",
              file=sys.stderr)
        return 4
    if not _verify_ledger_or_stop(specdir):
        return 1
    latest = _latest_gate_run(specdir)
    if latest is None:
        print("refused: no current gate run — run `gate run` first",
              file=sys.stderr)
        return 4
    row = next((g for g in latest["gates"] if g["gate"] == args.gate), None)
    if row is None or row["status"] != "SKIPPED":
        status = row["status"] if row else "absent"
        print(f"refused: gate `{args.gate}` is {status}, not SKIPPED — "
              "only a SKIPPED row is rulable", file=sys.stderr)
        return 4
    _append_ledger(specdir, "gate", {
        "action": "rule",
        "gate": args.gate,
        "detail": row["detail"],
        "ruling": args.ruling.strip(),
    })
    print(f"RULED {args.gate}: {args.ruling.strip()}")
    return 0


def cmd_validate_record(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if not _verify_ledger_or_stop(specdir):
        return 1
    src, text = _read_digest_file(args.digest)
    problems = digest_schema.validate("validator", None, text)
    if problems:
        print("\n".join(f"malformed: {p}" for p in problems))
        return 1
    reported = digest_schema.tools_report(text)
    missing = digest_schema.tools_missing("validator", reported)
    if missing:
        print(digest_schema.tools_refusal("validator", reported, missing))
        return 3
    fields = digest_schema.parse("validator", None, text)
    assert fields is not None

    _archive_digest(specdir, src, text, "validator.md")

    record = {
        "verdict": fields["verdict"],
        "gates": fields["gates"],
        "blocks": int(fields["blocks"]),
        "deviations": int(fields["deviations"]),
        "reasons": fields["reasons"],
        "recorded": _utc_now(),
    }
    _atomic_write(specdir / "runs" / "validate.json",
                  json.dumps(record, indent=2) + "\n")
    _append_ledger(specdir, "validate", {
        "verdict": fields["verdict"],
        "reasons": fields["reasons"],
        "digest_sha": _sha_text(text),
    }, records=("runs/validate.json",))
    print(f"recorded validator verdict: {fields['verdict']}")
    return 0


def cmd_lock(args) -> int:
    specdir = _spec_or_exit(args.spec)
    if not _verify_ledger_or_stop(specdir):
        return 1
    spec = docstate.read_spec(specdir)
    if not spec.get("exists") or spec.get("status") != "approved":
        print("refused: spec.md must carry `**Status**: approved` before "
              "locking", file=sys.stderr)
        return 4
    lock_path = specdir / "contract.lock.json"
    if lock_path.is_file() and not args.relock:
        print("refused: contract.lock.json already exists — pass --relock "
              "only on the user's explicit yes after a ruling changed the "
              "contract", file=sys.stderr)
        return 4
    fp = docstate.contract_fingerprint(specdir)
    repo = docstate.find_repo_root(specdir)
    base = None
    if repo is not None:
        res = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                             capture_output=True, text=True,
                             errors="replace")
        if res.returncode == 0:
            base = res.stdout.strip()
    payload = {
        "fingerprint": fp,
        "base": base,
        "locked_at": _utc_now(),
    }
    _atomic_write(specdir / "contract.lock.json",
                  json.dumps(payload, indent=2) + "\n")
    _append_ledger(specdir, "lock", {"fingerprint": fp, "base": base},
                   records=("contract.lock.json",))
    print(f"locked {specdir.name}: {fp[:16]}")
    return 0


def _resolve_brief_role(raw: str) -> str | None:
    if raw in contract.ROLES:
        return raw
    prefixed = f"factory-{raw}"
    if prefixed in contract.ROLES:
        return prefixed
    reviewer = f"factory-reviewer-{raw}"
    if reviewer in contract.ROLES:
        return reviewer
    return None


def _diff_inputs(specdir: Path) -> list[str]:
    """The diff file and path list the readers judge, or — when
    `review diff` skipped — the notice naming the files to read
    instead."""
    diff_file = specdir / "runs" / "review" / "diff.patch"
    paths_file = specdir / "runs" / "review" / "paths.txt"
    if diff_file.is_file() and paths_file.is_file():
        return [f"- Diff: {diff_file}", f"- Paths: {paths_file}"]
    tasks = docstate.read_tasks(specdir)
    touches = sorted({t for e in (tasks.get("entries") or [])
                      if not e["struck"] for t in e["touches"]})
    lines = ["- Diff: SKIPPED \u2014 read the files named in "
             "tasks' Touches: lines"]
    if touches:
        lines.append("- Touches: " + ", ".join(touches))
    return lines


def cmd_payload(args) -> int:
    specdir = _spec_or_exit(args.spec)
    role = _resolve_brief_role(args.role)
    if role is None:
        print(f"unknown role: {args.role}", file=sys.stderr)
        return 4

    model, model_step, effort = contract.ROLES[role]
    step = model_step or contract.MODEL_STEPS[model]
    if role == "factory-builder" and args.attempt is not None \
            and args.attempt >= contract.MAX_ATTEMPTS:
        step = "step-up"

    skill_dir = Path(__file__).resolve().parent.parent
    repo = docstate.find_repo_root(specdir)
    lines = [
        f"- Model step: {step}",
        f"- Reasoning effort: {effort}",
        f"- Protocol: {skill_dir / 'protocol' / 'shared-protocol.md'}",
    ]
    if role.startswith("factory-reviewer-"):
        lens = role.removeprefix("factory-reviewer-")
        lines.append(f"- Rubric: {skill_dir / 'protocol' / 'rubrics' / f'{lens}.md'}")
    lines += [
        f"- Spec: {specdir.name}",
        f"- Spec dir: {specdir}",
        f"- Repo root: {repo if repo else 'none'}",
    ]
    if role in ("factory-builder", "factory-spec-writer",
                "factory-test-writer"):
        # Write-capable roles write their digest to the file named here
        # (run.md § Digests) — builder-<T###>-a<N>.md for the builder,
        # <role>-a<N>.md otherwise; N is the --attempt, else 0.
        no = args.attempt if args.attempt is not None else 0
        tail = f"{args.task}-" if role == "factory-builder" else ""
        name = f"{role.removeprefix('factory-')}-{tail}a{no}.md"
        lines.append(f"- Digest file: {specdir / 'runs' / 'digests' / name}")

    if role == "factory-builder":
        if not args.task:
            print("builder payload requires --task T###", file=sys.stderr)
            return 2
        tasks = docstate.read_tasks(specdir)
        entry = _task_by_id(tasks, args.task) if tasks.get("exists") \
            else None
        if entry is None:
            print(f"unknown task: {args.task}", file=sys.stderr)
            return 4
        lines.append("")
        lines.append("### Task")
        lines.append(entry["block"])
        tests = docstate.read_tests(specdir)
        by_tc = {tc["id"]: tc for tc in (tests.get("entries") or [])}
        if entry["proves"]:
            lines.append("")
            lines.append("### Proofs")
            for tcid in entry["proves"]:
                tc = by_tc.get(tcid)
                if tc is None:
                    lines.append(f"- {tcid}: (not defined)")
                elif tc["manual"]:
                    lines.append(f"- {tcid}: MANUAL \u2014 "
                                 f"{tc['manual_why'] or ''}".rstrip())
                else:
                    lines.append(f"- {tcid}: `{tc['proof']}`")
        data = _review_data_raw(specdir)
        attempts = sorted(data.get("attempts") or [],
                          key=lambda a: int(a.get("attempt", 0)))
        if attempts:
            open_blocks = _open_blocks_in(attempts[-1])
            if open_blocks:
                lines.append("")
                lines.append("### Open findings from last attempt")
                for blk in open_blocks:
                    lines.append(blk["line_text"])
        notes = specdir / "notes" / f"{args.task}.md"
        if notes.is_file():
            lines.append("")
            lines.append(f"### Fix-round evidence (notes/{args.task}.md)")
            lines.append(notes.read_text(encoding="utf-8",
                                         errors="replace").rstrip("\n"))

    elif role.startswith("factory-reviewer-"):
        lines.append("")
        lines += _diff_inputs(specdir)
        data = _review_data_raw(specdir)
        attempts = sorted(data.get("attempts") or [],
                          key=lambda a: int(a.get("attempt", 0)))
        if attempts:
            open_blocks = _open_blocks_in(attempts[-1])
            if open_blocks:
                lines.append("")
                lines.append("### Open findings from previous attempt")
                for blk in open_blocks:
                    lines.append(blk["line_text"])

    elif role == "factory-validator":
        lines += _diff_inputs(specdir)
        latest_gates = _latest_gate_run(specdir)
        if latest_gates:
            lines.append("")
            lines.append("### Gates")
            for g in latest_gates["gates"]:
                lines.append(f"- {g['gate']}: {g['status']} \u2014 "
                             f"{g['detail']}")
        ledger = docstate.read_ledger(specdir)
        devs = [r["data"] for r in ledger["rows"]
                if r.get("kind") == "wave"
                and r.get("data", {}).get("action") == "done"
                and r.get("data", {}).get("deviation") not in (None, "none")]
        if devs:
            lines.append("")
            lines.append("### Builder deviations")
            for d in devs:
                lines.append(f"- {d['task']}: {d['deviation']}")
        data = _review_data_raw(specdir)
        if data.get("attempts"):
            lines.append("")
            lines.append("### Review findings")
            for att in data["attempts"]:
                for rev in (att.get("reviewers") or {}).values():
                    for f in rev.get("findings") or []:
                        lines.append(
                            f"- attempt {att['attempt']}: {f['line_text']} "
                            f"[{f.get('status', 'open')}"
                            + (f": {f['why']}" if f.get("why") else "")
                            + "]")

    elif role == "factory-test-writer":
        # Test-writer is blind to tech.md and tasks.md (run.md § Roles).
        lines.append(f"- Spec file: {specdir / 'spec.md'}")

    print("\n".join(lines))
    return 0


def cmd_ledger_verify(args) -> int:
    specdir = _spec_or_exit(args.spec)
    ledger = docstate.read_ledger(specdir)
    if ledger["valid"]:
        print("OK")
        return 0
    print(f"BROKEN: {ledger['problem']}")
    return 1


# --- CLI wiring ---------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="factory.py",
        description="spec-factory deterministic engine")
    sub = parser.add_subparsers(dest="verb", required=True)

    p = sub.add_parser("next")
    p.add_argument("spec")
    p.set_defaults(func=cmd_next)

    p = sub.add_parser("state")
    p.add_argument("spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_state)

    # wave
    wave = sub.add_parser("wave")
    wsub = wave.add_subparsers(dest="wave_verb", required=True)

    p = wsub.add_parser("plan")
    p.add_argument("spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_wave_plan)

    p = wsub.add_parser("claim")
    p.add_argument("spec")
    p.add_argument("--task", required=True)
    p.set_defaults(func=cmd_wave_claim)

    p = wsub.add_parser("done")
    p.add_argument("spec")
    p.add_argument("--task", required=True)
    p.add_argument("--digest", required=True)
    p.add_argument("--round", type=int, default=None)
    p.set_defaults(func=cmd_wave_done)

    p = wsub.add_parser("reopen")
    p.add_argument("spec")
    p.add_argument("--task", required=True)
    p.set_defaults(func=cmd_wave_reopen)

    # review
    review = sub.add_parser("review")
    rsub = review.add_subparsers(dest="review_verb", required=True)

    p = rsub.add_parser("plan")
    p.add_argument("spec")
    p.add_argument("--explain", action="store_true")
    p.set_defaults(func=cmd_review_plan)

    p = rsub.add_parser("diff")
    p.add_argument("spec")
    p.add_argument("--base", default=None)
    p.set_defaults(func=cmd_review_diff)

    p = rsub.add_parser("record")
    p.add_argument("spec")
    p.add_argument("--attempt", type=int, required=True)
    p.add_argument("--reviewer", required=True)
    p.add_argument("--digest", required=True)
    p.set_defaults(func=cmd_review_record)

    p = rsub.add_parser("verdict")
    p.add_argument("spec")
    p.set_defaults(func=cmd_review_verdict)

    p = rsub.add_parser("rework")
    p.add_argument("spec")
    p.add_argument("--attempt", type=int, required=True)
    p.add_argument("--override", action="store_true")
    p.set_defaults(func=cmd_review_rework)

    p = rsub.add_parser("resolve")
    p.add_argument("spec")
    p.add_argument("--finding", required=True)
    p.add_argument("--status", required=True)
    p.add_argument("--why", required=True)
    p.set_defaults(func=cmd_review_resolve)

    # gate
    gate = sub.add_parser("gate")
    gsub = gate.add_subparsers(dest="gate_verb", required=True)

    p = gsub.add_parser("run")
    p.add_argument("spec")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_gate_run)

    p = gsub.add_parser("rule")
    p.add_argument("spec")
    p.add_argument("--gate", required=True)
    p.add_argument("--ruling", required=True)
    p.set_defaults(func=cmd_gate_rule)

    # validate
    validate = sub.add_parser("validate")
    vsub = validate.add_subparsers(dest="validate_verb", required=True)

    p = vsub.add_parser("record")
    p.add_argument("spec")
    p.add_argument("--digest", required=True)
    p.set_defaults(func=cmd_validate_record)

    # lock
    p = sub.add_parser("lock")
    p.add_argument("spec")
    p.add_argument("--relock", action="store_true")
    p.set_defaults(func=cmd_lock)

    # payload
    p = sub.add_parser("payload")
    p.add_argument("spec")
    p.add_argument("--role", required=True)
    p.add_argument("--task", default=None)
    p.add_argument("--attempt", type=int, default=None)
    p.set_defaults(func=cmd_payload)

    # ledger
    ledger = sub.add_parser("ledger")
    lsub = ledger.add_subparsers(dest="ledger_verb", required=True)

    p = lsub.add_parser("verify")
    p.add_argument("spec")
    p.set_defaults(func=cmd_ledger_verify)

    return parser


_WRITING_VERBS = {
    cmd_wave_claim, cmd_wave_done, cmd_wave_reopen, cmd_review_diff,
    cmd_review_record, cmd_review_rework, cmd_review_resolve, cmd_gate_run,
    cmd_gate_rule, cmd_validate_record, cmd_lock,
}


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    specdir = docstate.find_spec(getattr(args, "spec", "") or "")
    if specdir is None or args.func is cmd_ledger_verify:
        return args.func(args)
    lock = None
    try:
        if args.func in _WRITING_VERBS:
            lock = _acquire_write_lock(specdir)
        if not _verify_ledger_or_stop(specdir):
            return 1
        return args.func(args)
    except FactoryError as exc:
        print(str(exc), file=sys.stderr)
        return exc.code
    finally:
        if lock is not None:
            _release_write_lock(lock)


if __name__ == "__main__":
    sys.exit(main())
