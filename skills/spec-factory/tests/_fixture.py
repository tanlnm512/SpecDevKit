"""Shared test fixture for spec-factory: temp git repo scaffolded from
the real templates, subprocess runner for factory.py, and verified
digest literals."""
from __future__ import annotations

import atexit
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_DIR / "scripts"
TEMPLATES = SKILL_DIR / "templates"
TEMPLATE_NAMES = ("intent.md", "spec.md", "tech.md", "tasks.md", "tests.md")

_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_ANGLE_TOKEN = re.compile(r"<[^<>]+?>", re.DOTALL)

BUILDER_T1 = (
    "tools: Read, Grep, Glob, Bash, Write, Edit\n"
    "digest: task T001 \u00b7 status implemented \u00b7 files 1 "
    "\u00b7 commit-line (demo) a \u00b7 deviation none \u00b7 note none\n"
)
BUILDER_T2 = (
    "tools: Read, Grep, Glob, Bash, Write, Edit\n"
    "digest: task T002 \u00b7 status implemented \u00b7 files 1 "
    "\u00b7 commit-line (demo) a \u00b7 deviation none \u00b7 note none\n"
)
REVIEW_BLOCK = (
    "tools: Read, Grep, Glob\n"
    "digest: lens code \u00b7 BLOCK 1 \u00b7 WARN 0 \u00b7 NIT 0\n"
    "F-code-01 \u00b7 BLOCK \u00b7 src/x.py:1 \u00b7 CODE-01 "
    "\u00b7 function is empty\n"
)
REVIEW_CLEAN = (
    "tools: Read, Grep, Glob\n"
    "digest: lens code \u00b7 BLOCK 0 \u00b7 WARN 0 \u00b7 NIT 0\n"
)
SECURITY_CLEAN = (
    "tools: Read, Grep, Glob\n"
    "digest: lens security \u00b7 BLOCK 0 \u00b7 WARN 0 \u00b7 NIT 0\n"
)
UX_CLEAN = (
    "tools: Read, Grep, Glob\n"
    "digest: lens ux \u00b7 BLOCK 0 \u00b7 WARN 0 \u00b7 NIT 0\n"
)
VALIDATOR = (
    "tools: Read, Grep, Glob\n"
    "digest: verdict APPROVE \u00b7 gates 4/4 green \u00b7 blocks 0 "
    "\u00b7 deviations 0 \u00b7 reasons none\n"
)


class RepoFixture(NamedTuple):
    root: Path
    spec_dir: Path
    scripts: Path


def _fill_chunk(chunk: str, short_head: str) -> str:
    chunk = chunk.replace("<version @ sha>", f"1.0.0 @ {short_head}")
    chunk = chunk.replace("<YYYY-MM-DD>", "2026-12-03")
    chunk = chunk.replace("<path-a>", "src/x.py")
    chunk = chunk.replace("<path-b>", "src/auth/login.py")
    chunk = chunk.replace("<repo check command>", "true")
    chunk = chunk.replace("`<command>`", "`true`")
    return _ANGLE_TOKEN.sub("x", chunk)


def _fill_template(text: str, short_head: str) -> str:
    # Keep HTML comments intact so commented template examples stay untouched.
    parts = _HTML_COMMENT.split(text)
    comments = _HTML_COMMENT.findall(text)
    out: list[str] = []
    for i, part in enumerate(parts):
        out.append(_fill_chunk(part, short_head))
        if i < len(comments):
            out.append(comments[i])
    return "".join(out)


def _git(repo: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True, timeout=60,
    )
    return res.stdout.strip()


def make_repo() -> RepoFixture:
    """Create a temp git repo on branch main with one commit holding
    src/x.py, src/auth/login.py, and a scaffolded specs/demo/. Caller
    cleans up root."""
    root = Path(tempfile.mkdtemp(prefix="spec-factory-repo-"))
    _git(root, "init", "-q")
    _git(root, "symbolic-ref", "HEAD", "refs/heads/main")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test")
    _git(root, "config", "commit.gpgsign", "false")

    (root / "src").mkdir(parents=True)
    (root / "src" / "x.py").write_text("def a():\n", encoding="utf-8")
    (root / "src" / "auth").mkdir(parents=True)
    (root / "src" / "auth" / "login.py").write_text(
        "def l():\n", encoding="utf-8")

    _git(root, "add", "src/x.py", "src/auth/login.py")
    _git(root, "commit", "--no-verify", "-q", "-m", "init")
    short_head = _git(root, "rev-parse", "--short=7", "HEAD")

    spec_dir = root / "specs" / "demo"
    spec_dir.mkdir(parents=True)
    for name in TEMPLATE_NAMES:
        raw = (TEMPLATES / name).read_text(encoding="utf-8")
        (spec_dir / name).write_text(
            _fill_template(raw, short_head), encoding="utf-8")

    _git(root, "add", "specs/demo")
    _git(root, "commit", "--amend", "--no-edit", "--no-verify", "-q")
    return RepoFixture(root=root, spec_dir=spec_dir, scripts=SCRIPTS)


def run(verb_args: list[str],
        cwd: Path | str | None = None) -> subprocess.CompletedProcess:
    """Run scripts/factory.py with verb_args in cwd."""
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "factory.py"), *verb_args],
        cwd=str(cwd) if cwd is not None else None,
        capture_output=True, text=True, timeout=60,
    )


def digest_file(text: str, directory: Path | None = None) -> Path:
    """Write digest text to a temp file and return its path."""
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".md",
        dir=str(directory) if directory is not None else None,
        delete=False,
    ) as fh:
        fh.write(text)
        path = Path(fh.name)
    if directory is None:
        atexit.register(path.unlink, missing_ok=True)
    return path
