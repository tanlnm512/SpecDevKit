#!/usr/bin/env python3
"""review_select.py — which reviewers the contract and the diff select.

select_reviewers(surfaces, risk, changed_paths) is a pure function over
the contract's selection table (run.md § Reviewer selection): `code`
always; `security`, `ux` and `ui` when a surface, a changed path, or
`Risk: high` selects them — in the fixed order code, security, ux, ui,
one entry per reviewer, with the reason that selected them. A contract
with no surfaces and no changed paths selects `code` alone — never an
empty panel. A `.md` path selects nothing.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import contract  # noqa: E402

# The tables live in contract.py as regex sources; they are compiled
# once here. re.search against the repo-relative path.
_COMPILED = {
    reviewer: [re.compile(source)
               for source in contract.PATH_PATTERNS[reviewer]]
    for reviewer in contract.REVIEWERS if reviewer in contract.PATH_PATTERNS
}


def _path_matches(reviewer: str, path: str) -> bool:
    return any(p.search(path) for p in _COMPILED[reviewer])


def select_reviewers(surfaces, risk, changed_paths) -> list[tuple[str, str]]:
    """The panel as [(reviewer, reason)], in the fixed order code,
    security, ux, ui. `surfaces` is the spec's declared surface list,
    `risk` its Risk header (absent reads medium), `changed_paths` the
    diff's path list. `Risk: high` selects all four with `risk: high`
    on each; otherwise `code` runs `always` and each other reviewer
    reports the matching surface, else the first matching path."""
    surfaces = [s for s in (surfaces or []) if s]
    risk = (risk or "").lower()
    if risk == "high":
        return [(reviewer, "risk: high") for reviewer in contract.REVIEWERS]
    paths = [p for p in (changed_paths or [])
             if p and not p.endswith(".md")]
    panel: list[tuple[str, str]] = [("code", "always")]
    for reviewer in contract.REVIEWERS[1:]:
        wanted = contract.REVIEWER_SURFACES[reviewer]
        surface = next((s for s in surfaces if s in wanted), None)
        if surface is not None:
            panel.append((reviewer, f"surface: {surface}"))
            continue
        hit = next((p for p in paths if _path_matches(reviewer, p)), None)
        if hit is not None:
            panel.append((reviewer, f"path: {hit}"))
    return panel
