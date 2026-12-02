#!/usr/bin/env python3
"""
merge.py - merge and normalize the Wave 1 analyst reports into one matrix.

Reads every *.md in WAVE1, extracts each fenced ```json block, keeps the
objects that are rows (keys: skill, unit, lens_or_step), normalizes the
recommendation fields, joins each report's section-3 summary table
(quality-first / balanced / cost-first) and its section-2 `**Recommended**`
prose per (unit, lens), applies the calibration rulings recorded in
`calibration-overrides.json`, and writes WAVE2/matrix.json, WAVE2/matrix.md and
WAVE2/appendix-c.md.

Runs unchanged as more reports land (no skill list is hardcoded beyond the
display order). Stdlib only. Read-only on WAVE1.

Normalization rules (applied mechanically; nothing is invented):
  model step  : the FIRST ladder word in recommended_model_step - economy |
                standard | step-up - where `frontier`, `step up` and
                `step-up` in a report all read as the kit's `<model>+1`
                (the word `frontier` is reserved by GLOSSARY.md:58 for the
                graph's ready nodes; ruling R-14 renamed the top step).
                Everything after the word is kept in `variants`. A value that
                starts with n/a and says "rides" is a step inside a parent
                spawn -> rides_parent=true (kept in the appendix, excluded
                from the tables); any other n/a is a unit that does not
                exist -> no_unit=true.
  effort      : the first effort word (low | medium | high); null on
                rides_parent / no_unit rows (their "alone" hint is kept).
  confidence  : coarse level from the first word; `medium-high` coarsens DOWN
                to medium; the raw string is kept.
  today       : sonnet -> economy, inherit / session -> standard; an effort of
                none / n/a renders as "-".
  downstream  : coarse label read off the raw string - `both` when it names a
                mechanical AND a human check, else mechanical / human-gate /
                none.
  cells       : the section-3 table cell wins (middle dots read as `/`,
                `frontier` reads as `step-up`, `(today)` reads as
                `(= today's step)`); an empty cell is filled from the
                section-2 Recommended prose when that prose states the
                variant; a quality-first cell the analyst left empty shows the
                balanced value (quality-first is the recommendation, R-1) and
                `quality_first_source` stays empty in matrix.json.

Rulings (calibration-overrides.json, a dict):
  overrides       list of {"id", "match": {field: exact value}, "set": {field: value}, "why"}
                  - moves or confirms a cell; the analyst's own text is kept as
                  `analyst_<field>`; a match that finds no row is a WARN.
  re_attribution  list of {"id", "match", "rows": [{unit, lens_or_step, set, note}]}
                  - a row the analyst filed under the wrong unit is kept
                  (flag `re_attributed`, hidden) and replaced by the listed rows,
                  each a copy of it with the `set` fields applied (R-10).
  added_rows      list of {"id", "row": {...}} - a unit no analyst scored but a
                  ruling adds (R-7); flagged `added_by`.
  evidence_fixes  list of {"report", "old", "new"} - a path:line correction on an
                  evidence quote (the quote text is kept); an `old` that matches
                  no evidence string is a WARN.
"""
from __future__ import annotations

import argparse
import copy
import datetime as _dt
import hashlib
import json
import pathlib
import re
import sys

LADDER = ("economy", "standard", "step-up")
STEP_ALIASES = (("step-up", "step-up"), ("step up", "step-up"), ("frontier", "step-up"),
                ("economy", "economy"), ("standard", "standard"))
EFFORTS = ("low", "medium", "high")
SKILL_ORDER = ["spec-discover", "spec-define", "spec-design", "spec-build",
               "spec-review", "spec-ship", "spec-release"]
ROW_KEYS = ("skill", "unit", "lens_or_step")
STOP = {"the", "a", "an", "of", "and", "or", "to", "with", "s", "in", "on", "for"}
DASH = "\u2014"
DAG = "\u2020"


# ---------------------------------------------------------------- text helpers
def fence_blocks(text: str):
    """Every fenced block as (tag, start_line, content)."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        m = re.match(r"^\s*```(\w*)\s*$", lines[i])
        if m:
            j, buf = i + 1, []
            while j < len(lines) and not re.match(r"^\s*```\s*$", lines[j]):
                buf.append(lines[j])
                j += 1
            out.append((m.group(1).lower(), i + 1, "\n".join(buf)))
            i = j + 1
        else:
            i += 1
    return out


def section(text: str, num: int) -> str:
    m = re.search(r"^## %d\b[^\n]*\n(.*?)(?=^## \d|\Z)" % num, text, re.S | re.M)
    return m.group(1) if m else ""


def split_cells(line: str):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", s)]


def parse_md_table(sec: str):
    rows = [split_cells(l) for l in sec.split("\n") if l.strip().startswith("|")]
    if len(rows) < 3:
        return [], []
    return [c.lower() for c in rows[0]], rows[2:]


def col_key(header: str) -> str | None:
    if "unit" in header:
        return "unit"
    if "lens" in header:
        return "lens"
    if "balanced" in header:
        return "balanced"
    if "cost-first" in header or "cost first" in header:
        return "cost_first"
    if "quality-first" in header or "quality first" in header:
        return "quality_first"
    if "confidence" in header:
        return "confidence"
    return None


def table_rows(sec: str):
    header, data = parse_md_table(sec)
    keys = [col_key(h) for h in header]
    out = []
    for cells in data:
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue  # a stray separator line
        rec = {}
        for k, c in zip(keys, cells):
            if k:
                rec[k] = c
        if "unit" in rec:
            out.append(rec)
    return out


def recommended_prose(text: str):
    """[(unit, step, recommended-line), ...] from the section-2 sub-headings."""
    out = []
    for part in re.split(r"^### ", section(text, 2), flags=re.M)[1:]:
        head, _, body = part.partition("\n")
        head = head.strip().strip('"')
        unit, step = split_heading(head)
        m = re.search(r"^\*\*Recommended\*\*[^\n]*", body, re.M)
        out.append((unit, step, m.group(0).strip() if m else ""))
    return out


def split_heading(head: str):
    for sep in (" " + DASH + " ", " \u2013 ", " - "):
        if sep in head:
            u, _, s = head.partition(sep)
            return u.strip(), s.strip()
    return head.strip(), ""


def tokens(s: str):
    return {t for t in re.split(r"[^a-z0-9]+", (s or "").lower()) if t and t not in STOP}


def overlap(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


def match_by_unit(rows, cands, label_of, threshold=0.6):
    """Greedy one-to-one match of rows to candidates within the same unit."""
    pairs = []
    for ri, r in enumerate(rows):
        for ci, c in enumerate(cands):
            if c[0] == r["unit"]:
                s = overlap(r["lens_or_step"], label_of(c))
                if s >= threshold:
                    pairs.append((s, ri, ci))
    pairs.sort(key=lambda p: (-p[0], p[1], p[2]))
    taken_r, taken_c, out = set(), set(), {}
    for s, ri, ci in pairs:
        if ri in taken_r or ci in taken_c:
            continue
        taken_r.add(ri)
        taken_c.add(ci)
        out[ri] = (ci, round(s, 2))
    return out


# ----------------------------------------------------------- normalization fns
def first_word(text: str, words):
    best = None
    for w in words:
        m = re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", text, re.I)
        if m and (best is None or m.start() < best[0] or
                  (m.start() == best[0] and len(w) > len(best[1]))):
            best = (m.start(), w)
    return best


def first_step_word(text: str):
    """(position, canonical step, matched text) of the earliest ladder word, or None."""
    best = None
    for w, canon in STEP_ALIASES:
        m = re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", text, re.I)
        if m and (best is None or m.start() < best[0] or
                  (m.start() == best[0] and len(w) > len(best[2]))):
            best = (m.start(), canon, w)
    return best


def norm_step(raw):
    s = (raw or "").strip()
    low = s.lower()
    if low.startswith("n/a") or low.startswith("none") or low.startswith("no spawn"):
        if "rides" in low or "inseparable" in low:
            return None, True, False
        return None, False, True
    if low.startswith("rides"):
        return None, True, False
    hit = first_step_word(low)
    if not hit:
        return None, False, False
    return hit[1], False, False


def step_variants(raw: str, step: str | None) -> str:
    if not step:
        return ""
    hit = first_step_word(raw or "")
    if not hit:
        return ""
    rest = raw.strip()[hit[0] + len(hit[2]):].strip(" " + DASH + "\u2013-:;,.")
    return rest


def norm_effort(raw, rides, no_unit):
    s = (raw or "").strip().lower()
    if rides or no_unit or not s or s.startswith("n/a"):
        return None
    hit = first_word(s, EFFORTS)
    return hit[1] if hit else None


def norm_conf(raw):
    s = (raw or "").strip()
    if not s or s.startswith(DASH) or s.lower().startswith("n/a"):
        return None, s
    w = re.split(r"[\s;,(]+", s, maxsplit=1)[0].lower()
    if w.startswith("high"):
        return "high", s
    if w.startswith("med"):
        return "medium", s  # medium-high coarsens DOWN
    if w.startswith("low"):
        return "low", s
    return None, s


def norm_today(model_raw, effort_raw):
    m = (model_raw or "").strip()
    low = m.lower()
    if low.startswith("sonnet"):
        step = "economy"
    elif low.startswith("inherit") or low.startswith("session") or (
            low.startswith("none") and "session" in low):
        step = "standard"
    elif low.startswith("rides"):
        step = "rides the spawn"
    elif low.startswith("brief model"):
        step = "economy + the round-4 `Model:` line"
    elif not low or low.startswith("n/a"):
        step = None
    else:
        step = m
    e = (effort_raw or "").strip()
    el = e.lower()
    eff = DASH if (not el or el.startswith("none") or el.startswith("n/a")) else e
    return step, eff


def norm_cell(s: str) -> str:
    """A section-3 cell in the report's vocabulary: `frontier` -> `step-up`,
    middle dots -> ` / `, `(today)` -> `(= today's step)`."""
    if not s:
        return s
    s = re.sub(r"(?<![a-z])frontier(?![a-z])", "step-up", s, flags=re.I)
    s = s.replace(" \u00b7 ", " / ").replace("\u00b7", "/")
    s = re.sub(r"\s*/\s*", " / ", s)
    s = s.replace("(= today)", "(= today's step)").replace("(today)", "(= today's step)")
    return s.strip()


def qualify_d_numbers(s: str, skill: str) -> str:
    """A bare `D-###` in a row label is ambiguous in this kit (the numbers collide
    across skills), so it is printed with its skill: `retired by D-063` ->
    `retired by spec-design D-063` when the row is spec-design's."""
    if not s:
        return s
    return re.sub(r"(?<![\w-])(D-\d{3})\b", lambda m: m.group(1) if (skill + " " + m.group(1)) in s else "%s %s" % (skill, m.group(1)), s)


_HUMAN = re.compile(r"human|user|owner|sign-off|\byes\b", re.I)
_MECH = re.compile(r"mechanical", re.I)
_NEGATED = re.compile(r"\b(no|none|not|without)\s+(an?\s+|any\s+|only\s+\w+\s+)?(mechanical|human)([- ]gate)?\b[^;)]*", re.I)


def norm_downstream(raw):
    """Coarse label, faithful to the analyst's leading word when there is one."""
    s = (raw or "").strip()
    if not s or s.lower().startswith("n/a"):
        return None
    s = _NEGATED.sub(" ", s)
    low = s.lower()
    if low.startswith("both"):
        return "both"
    if low.startswith("mechanical") or low.startswith("human"):
        label_seg = low.split(":", 1)[0]
        has_m, has_h = bool(_MECH.search(label_seg)), bool(_HUMAN.search(label_seg))
        if has_m and has_h:
            return "both"
        return "mechanical" if has_m else "human-gate"
    has_m, has_h = bool(_MECH.search(low)), bool(_HUMAN.search(low))
    if has_m and has_h:
        return "both"
    if has_m:
        return "mechanical"
    if has_h:
        return "human-gate"
    if re.search(r"\bnone\b", low):
        return "none"
    return s


def inline_variant(prose: str, which: str) -> str:
    """`**Cost-first: X**` or `cost-first: X` inside the Recommended prose."""
    if not prose:
        return ""
    m = re.search(r"\*\*" + which + r"\s*:\s*(.+?)\*\*", prose, re.I)
    if m:
        return m.group(1).strip().rstrip(".")
    m = re.search(which + r"\s*[:=]\s*([^;).]+)", prose, re.I)
    if m:
        return m.group(1).strip()
    return ""


# ------------------------------------------------------------------ the merge
def load_rows(report: pathlib.Path, warnings: list):
    text = report.read_text(encoding="utf-8")
    rows, blocks_seen, skipped = [], 0, []
    for tag, line_no, content in fence_blocks(text):
        body = content.strip()
        if tag != "json" and not (tag == "" and body[:1] in "[{" and '"skill"' in body):
            continue
        blocks_seen += 1
        try:
            obj = json.loads(content)
        except json.JSONDecodeError as exc:
            warnings.append("%s: json block at line %d failed to parse (%s); "
                            "falling back to one object per line" % (report.name, line_no, exc.msg))
            obj = []
            for off, ln in enumerate(content.split("\n")):
                t = ln.strip().rstrip(",")
                if t.startswith("{"):
                    try:
                        obj.append(json.loads(t))
                    except json.JSONDecodeError as exc2:
                        warnings.append("%s: line %d dropped (%s)" % (report.name, line_no + off + 1, exc2.msg))
        if isinstance(obj, dict):
            obj = obj.get("rows") if isinstance(obj.get("rows"), list) else [obj]
        for o in obj:
            if isinstance(o, dict) and all(k in o for k in ROW_KEYS):
                rows.append(o)
            else:
                skipped.append(line_no)
    return text, rows, blocks_seen, skipped


def normalize(rows, text, report: pathlib.Path, warnings: list):
    # both candidate lists are (unit, label, payload) so one matcher serves both
    trows = [(t.get("unit", ""), t.get("lens", ""), t) for t in table_rows(section(text, 3))]
    prows = recommended_prose(text)
    tmatch = match_by_unit(rows, trows, lambda c: c[1])
    pmatch = match_by_unit(rows, prows, lambda c: c[1])
    out = []
    for i, r in enumerate(rows):
        step_raw = str(r.get("recommended_model_step", "") or "")
        eff_raw = str(r.get("recommended_effort", "") or "")
        step, rides, no_unit = norm_step(step_raw)
        if not step and not rides and not no_unit:
            warnings.append("%s: row %d (%s / %s) - no ladder word in %r" % (
                report.name, i + 1, r["unit"], r["lens_or_step"], step_raw))
        effort = norm_effort(eff_raw, rides, no_unit)
        conf_level, conf_raw = norm_conf(str(r.get("confidence", "") or ""))
        today_step, today_eff = norm_today(str(r.get("current_model", "") or ""),
                                           str(r.get("current_effort", "") or ""))
        alone = ""
        if rides:
            a_step = first_step_word(step_raw.lower())
            a_eff = first_word(eff_raw.lower(), EFFORTS)
            if a_step or a_eff:
                alone = "%s / %s" % (a_step[1] if a_step else DASH, a_eff[1] if a_eff else DASH)
        t = trows[tmatch[i][0]][2] if i in tmatch else {}
        prose = prows[pmatch[i][0]][2] if i in pmatch else ""
        if i not in tmatch and trows:
            warnings.append("%s: no section-3 row matched (%s / %s)" % (report.name, r["unit"], r["lens_or_step"]))
        # an analyst's bold cell marks "changes vs today"; keep the signal, drop the markers
        emphasized = t.get("balanced", "").startswith("**")
        t_clean = {k: norm_cell(v.replace("**", "")) for k, v in t.items()}
        balanced = t_clean.get("balanced", "") or (("%s / %s" % (step, effort)) if step and effort else "")
        cost_first = t_clean.get("cost_first", "") or norm_cell(inline_variant(prose, "cost-first"))
        quality_first = t_clean.get("quality_first", "") or norm_cell(inline_variant(prose, "quality-first"))
        cost_first = "" if cost_first.strip() == DASH else cost_first
        quality_first = "" if quality_first.strip() == DASH else quality_first
        rec = {
            "skill": r["skill"],
            "unit": r["unit"],
            "lens_or_step": qualify_d_numbers(r["lens_or_step"], r["skill"]),
            "what_it_does": r.get("what_it_does", ""),
            "current_model": r.get("current_model", ""),
            "current_effort": r.get("current_effort", ""),
            "today_step": today_step,
            "today_effort": today_eff,
            "reasoning_depth": r.get("reasoning_depth", ""),
            "format_precision": r.get("format_precision", ""),
            "context_volume": r.get("context_volume", ""),
            "exploration_breadth": r.get("exploration_breadth", ""),
            "blast_radius": r.get("blast_radius", ""),
            "downstream_verification": r.get("downstream_verification", ""),
            "downstream_coarse": norm_downstream(r.get("downstream_verification", "")),
            "self_correction_available": r.get("self_correction_available", ""),
            "spawns_per_run": r.get("spawns_per_run", ""),
            "recommended_model_step": step,
            "recommended_effort": effort,
            "recommended_model_step_raw": step_raw,
            "recommended_effort_raw": eff_raw,
            "variants": step_variants(step_raw, step),
            "rides_parent": rides,
            "no_unit": no_unit,
            "re_attributed": False,
            "added_by": "",
            "alone_recommendation": alone,
            "balanced": balanced,
            "balanced_source": "section-3 table" if t_clean.get("balanced") else ("json" if balanced else ""),
            "balanced_emphasized_by_analyst": emphasized,
            "analyst_balanced": balanced,
            "calibration_rulings": [],
            "cost_first": cost_first,
            "analyst_cost_first": cost_first,
            "quality_first": quality_first,
            "analyst_quality_first": quality_first,
            "quality_first_source": "section-3 table" if t_clean.get("quality_first") else ("section-2 prose" if quality_first else ""),
            "confidence_level": conf_level,
            "confidence_raw": conf_raw,
            "rationale": r.get("rationale", ""),
            "recommended_prose": norm_cell(prose),
            "evidence_count": len(r.get("evidence", []) or []),
            "evidence": list(r.get("evidence", []) or []),
            "source_report": report.name,
            "source_row": i + 1,
        }
        out.append(rec)
    return out


def apply_evidence_fixes(rows, fixes, warnings):
    """Replace a cited path:line on an evidence quote; the quote itself is kept."""
    for fx in fixes or []:
        hit = False
        for r in rows:
            if r["source_report"] != fx["report"]:
                continue
            for i, ev in enumerate(r["evidence"]):
                if ev == fx["old"]:
                    r["evidence"][i] = fx["new"]
                    r.setdefault("evidence_fixed", []).append(i)
                    hit = True
        if not hit:
            warnings.append("evidence fix matched no quote (%s: %s)" % (fx["report"], fx["old"][:60]))


def apply_re_attribution(rows, specs, warnings):
    """Keep a mis-filed row (hidden) and replace it in the tables by the listed rows."""
    for sp in specs or []:
        hits = [r for r in rows if not r.get("_split") and
                all(r.get(k) == v for k, v in sp["match"].items())]
        if not hits:
            warnings.append("re-attribution %s matched no row (%s)" % (sp.get("id", "?"), sp["match"]))
            continue
        for r in hits:
            r["_split"] = True
            r["re_attributed"] = True
            r["calibration_rulings"].append(sp.get("id", "?"))
            r["calibration_note"] = sp.get("why", "")
            for piece in sp["rows"]:
                new = copy.deepcopy(r)
                new.pop("_split", None)
                new["re_attributed"] = False
                new["unit"] = piece["unit"]
                new["lens_or_step"] = piece["lens_or_step"]
                new["calibration_rulings"] = list(piece.get("also", sp.get("also", [])))
                new["split_from"] = "%s / %s" % (r["unit"], r["lens_or_step"])
                new["split_note"] = piece.get("note", "")
                new["evidence_fixed"] = list(r.get("evidence_fixed", []))
                if not piece.get("analyst_cells"):
                    # the analyst never scored this piece on its own: its cells are the ruling's
                    new["analyst_balanced"] = new["analyst_cost_first"] = new["analyst_quality_first"] = ""
                for field, value in piece.get("set", {}).items():
                    if field == "evidence":
                        new["evidence"] = list(value)
                        new["evidence_count"] = len(value)
                        continue
                    new[field] = value
                if new.get("recommended_model_step") and new.get("recommended_effort"):
                    new["recommended_model_step_raw"] = "%s / %s" % (new["recommended_model_step"], new["recommended_effort"])
                rows.append(new)


def add_rows(rows, specs, warnings):
    for sp in specs or []:
        row = copy.deepcopy(sp["row"])
        row.setdefault("current_model", "inherit (session)")
        row.setdefault("current_effort", "none")
        step, rides, no_unit = norm_step(str(row.get("recommended_model_step", "")))
        effort = norm_effort(str(row.get("recommended_effort", "")), rides, no_unit)
        conf_level, conf_raw = norm_conf(str(row.get("confidence", "")))
        today_step, today_eff = norm_today(str(row.get("current_model", "")), str(row.get("current_effort", "")))
        row.update({
            "recommended_model_step": step, "recommended_effort": effort,
            "recommended_model_step_raw": str(row.get("recommended_model_step", "")),
            "recommended_effort_raw": str(row.get("recommended_effort", "")),
            "variants": "", "rides_parent": rides, "no_unit": no_unit, "re_attributed": False,
            "added_by": sp.get("id", "?"), "alone_recommendation": "",
            "today_step": today_step, "today_effort": today_eff,
            "downstream_coarse": norm_downstream(row.get("downstream_verification", "")),
            "balanced_source": "ruling", "balanced_emphasized_by_analyst": False,
            "analyst_balanced": "", "analyst_cost_first": "", "analyst_quality_first": "",
            "quality_first_source": "ruling" if row.get("quality_first") else "",
            "confidence_level": conf_level, "confidence_raw": conf_raw,
            "recommended_prose": "", "rationale": row.get("rationale", ""),
            "evidence_count": len(row.get("evidence", []) or []),
            "source_report": sp.get("source", "ruling"),
            "source_row": None, "calibration_rulings": [sp.get("id", "?")] if sp.get("id") else [],
            "calibration_note": sp.get("why", ""),
        })
        row.setdefault("cost_first", "")
        row.setdefault("quality_first", "")
        if not row["balanced"]:
            row["balanced"] = "%s / %s" % (step, effort)
        rows.append(row)


def md_cell(s: str) -> str:
    return (str(s if s is not None else "")).replace("|", "\\|").replace("\n", " ")


def fmt_conf(rec) -> str:
    lvl = rec.get("confidence_level")
    raw = rec.get("confidence_raw") or ""
    if not lvl:
        return raw or DASH  # e.g. a derived row: the raw string says so
    return lvl if raw.lower() == lvl else "%s (raw: %s)" % (lvl, raw)


def qf_cell(rec) -> str:
    """Quality-first is the recommendation (R-1): an empty variant shows the balanced value."""
    return rec.get("quality_first") or rec.get("balanced") or DASH


def cf_cell(rec) -> str:
    return rec.get("cost_first") or (DASH + " (none offered)")


def balanced_cell(rec) -> str:
    cell = rec.get("balanced") or DASH
    if rec.get("balanced_emphasized_by_analyst"):
        cell = "**%s**" % cell
    if rec.get("calibration_rulings"):
        cell += " " + " ".join(DAG + c for c in rec["calibration_rulings"])
    return cell


def coarse_blast(s: str) -> str:
    """The leading level of the analyst's blast score (the full text is in Appendix C)."""
    s = (s or "").strip()
    if not s or s.lower().startswith("n/a"):
        return DASH
    m = re.match(r"((?:low|medium|high)(?:-(?:low|medium|high))?(?:\s*\([^)]*\))?\s+to\s+(?:low|medium|high)(?:\s*\([^)]*\))?)", s, re.I)
    if m:
        return m.group(1)
    m = re.match(r"(low-medium|medium-high|low|medium|high)", s, re.I)
    return m.group(1).lower() if m else s


def hidden_reason(r) -> str:
    if r.get("re_attributed"):
        return "re-attributed by %s" % " ".join(DAG + c for c in r["calibration_rulings"])
    if r.get("no_unit"):
        return "no such unit"
    return "rides the spawn"


def render_markdown(all_rows, sources, warnings) -> str:
    by_skill = {}
    for r in all_rows:
        by_skill.setdefault(r["skill"], []).append(r)
    ordered = [s for s in SKILL_ORDER if s in by_skill] + sorted(s for s in by_skill if s not in SKILL_ORDER)
    L = ["# Merged matrix - model step and effort per unit", "",
         "Generated by `merge.py` from %d report(s): %s." % (
             len([s for s in sources if s["rows"]]),
             ", ".join("`%s` (%d rows)" % (s["report"], s["rows"]) for s in sources if s["rows"])),
         "",
         "Ladder: **economy** = the cheap-tier alias (today `sonnet` in a brief, omp `@smol`) / **standard** = `inherit`, the session's model / "
         "**step-up** = one model step up, the kit's `<model>+1`. Effort: low / medium / high. Cells: `step / effort`. "
         "Rename note: the six earlier Wave 1 reports wrote `frontier` for the top step; `merge.py` normalizes it to `step-up` "
         "because `GLOSSARY.md:58` reserves *frontier* for the graph's ready nodes - the word survives below only inside two analysts' "
         "verbatim row labels that use it in that GLOSSARY sense (the grill's open questions; the graph's ready-set loop).",
         "",
         "- **today** = the brief's `model:` line (or the session for orchestrator rows) and its `effort:` line; `" + DASH + "` = no effort line exists.",
         "- **blast** = the leading level of the analyst's score; the full text, with every other score, is in Appendix C and `matrix.json`.",
         "- **downstream check** = coarse label read off the analyst's raw string (mechanical / human-gate / both / none).",
         "- **quality-first** is the recommendation (ruling R-1). Where the analyst stated no separate variant it shows the balanced value; "
         "`matrix.json` keeps that fact (`quality_first_source` empty).",
         "- **cost-first** `" + DASH + " (none offered)` = the analyst offered nothing cheaper; balanced is the floor.",
         "- **confidence** = coarse level from the analyst's first word (`medium-high` coarsens down to `medium`); a compound raw string is shown after `raw:`.",
         "- **bold** balanced cell = the analyst bolded it (it changes vs today). A dagger (`" + DAG + "C-n`, `" + DAG + "R-n`) = a ruling in `calibration.md` moved or confirmed this cell; "
         "the analyst's own value is in `matrix.json` as `analyst_<field>`.",
         "- Rows that ride a parent spawn, name a unit that does not exist, or were re-attributed to another unit (R-10) are listed under each table and kept in `matrix.json`; they are in no role table.",
         ""]
    applied = [r for r in all_rows if r["calibration_rulings"]]
    if applied:
        L += ["## Rulings applied (`calibration-overrides.json`)", ""]
        for r in applied:
            tags = " ".join(DAG + c for c in r["calibration_rulings"])
            if r.get("re_attributed"):
                targets = [n for n in all_rows if n.get("split_from") == "%s / %s" % (r["unit"], r["lens_or_step"])]
                L.append("- %s %s / %s (%s): re-attributed - not a row of this unit; its work is now scored as %s" % (
                    tags, r["skill"], r["unit"], r["lens_or_step"],
                    " + ".join("`%s / %s (%s)`" % (n["skill"], n["unit"], n["lens_or_step"]) for n in targets) or "(no target row)"))
                continue
            L.append("- %s %s / %s (%s): quality-first `%s`; balanced `%s`; cost-first `%s`%s%s" % (
                tags, r["skill"], r["unit"], r["lens_or_step"],
                qf_cell(r), r["balanced"] or DASH, cf_cell(r),
                ("; analyst: balanced `%s`" % r["analyst_balanced"]) if r.get("analyst_balanced") and r["analyst_balanced"] != r["balanced"] else "",
                "; analyst: quality-first `%s`" % r["analyst_quality_first"] if r.get("analyst_quality_first") and r["analyst_quality_first"] != qf_cell(r) and "R-5" in r["calibration_rulings"] else ""))
        L.append("")
    if warnings:
        L += ["## Merge warnings", ""] + ["- " + w for w in warnings] + [""]
    for skill in ordered:
        rows = by_skill[skill]
        shown = [r for r in rows if not r["rides_parent"] and not r["no_unit"] and not r["re_attributed"]]
        hidden = [r for r in rows if r["rides_parent"] or r["no_unit"] or r["re_attributed"]]
        L += ["## %s (%d rows: %d shown, %d riding a parent spawn, non-existent or re-attributed)" % (skill, len(rows), len(shown), len(hidden)), "",
              "| unit | lens/step | reasoning | blast | downstream check | today | quality-first | balanced | cost-first | confidence |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for r in shown:
            L.append("| %s | %s | %s | %s | %s | %s / %s | %s | %s | %s | %s |" % (
                md_cell(r["unit"]), md_cell(r["lens_or_step"]), md_cell(r["reasoning_depth"]),
                md_cell(coarse_blast(r["blast_radius"])),
                md_cell(r["downstream_coarse"] or r["downstream_verification"]),
                md_cell(r["today_step"] or DASH), r["today_effort"],
                md_cell(qf_cell(r)), md_cell(balanced_cell(r)),
                md_cell(cf_cell(r)), md_cell(fmt_conf(r))))
        if hidden:
            L += ["", "_Riding a parent spawn, non-existent, or re-attributed (kept for the record):_", ""]
            for r in hidden:
                L.append("- %s / %s: %s%s%s (%s: %s)" % (
                    r["unit"], r["lens_or_step"], hidden_reason(r),
                    ("; alone it would take %s" % r["alone_recommendation"]) if r["alone_recommendation"] else "",
                    ("; its content now sits under %s" % r["split_from"]) if r.get("split_from") else "",
                    "raw", r["recommended_model_step_raw"]))
        L.append("")
    return "\n".join(L)


def render_appendix_c(all_rows, sources) -> str:
    by_skill = {}
    for r in all_rows:
        by_skill.setdefault(r["skill"], []).append(r)
    ordered = [s for s in SKILL_ORDER if s in by_skill] + sorted(s for s in by_skill if s not in SKILL_ORDER)
    L = ["## 8. Appendix C - per-unit evidence (one line per row)", "",
         "Scores in the order reasoning depth, format precision, context volume, exploration breadth, blast radius; then the downstream check, "
         "the three columns (quality-first = the recommendation; balanced; cost-first), confidence, source report (row number). "
         "`rides` = a step inside a parent spawn; `none` = the unit does not exist; `re-attributed` = filed under another unit by ruling R-10. "
         "Generated by `merge.py` from %d rows; the full rows with quotes are in `matrix.json`." % len(all_rows), ""]
    for skill in ordered:
        L.append("**%s**" % skill)
        L.append("")
        for r in by_skill[skill]:
            if r["rides_parent"]:
                rec = "rides the spawn (alone: %s)" % (r["alone_recommendation"] or DASH)
            elif r["no_unit"]:
                rec = "none"
            elif r["re_attributed"]:
                rec = "re-attributed under %s" % r.get("split_from", DASH)
            else:
                rec = "quality-first %s; balanced %s%s; cost-first %s" % (
                    qf_cell(r), r["balanced"],
                    (" (" + " ".join(DAG + c for c in r["calibration_rulings"]) + "; analyst: %s)" % (r["analyst_balanced"] or DASH))
                    if r["calibration_rulings"] and r.get("analyst_balanced") and r["analyst_balanced"] != r["balanced"] else "",
                    cf_cell(r))
            L.append("- %s / %s: %s, %s, %s, %s, %s; downstream %s; %s; confidence %s; %s%s" % (
                r["unit"], r["lens_or_step"], r["reasoning_depth"], r["format_precision"], r["context_volume"],
                r["exploration_breadth"], r["blast_radius"], r["downstream_coarse"] or DASH, rec,
                r["confidence_level"] or DASH, r["source_report"],
                (" #%s" % r["source_row"]) if r.get("source_row") else ""))
        L.append("")
    return "\n".join(L)


def apply_overrides(rows, overrides, warnings):
    """Apply the calibration rulings (wave2/calibration.md) to the cells.

    Each override: {"id": "C-1", "match": {"skill": ..., "unit": ..., "lens_or_step": exact text},
                    "set": {"balanced": "standard / medium", "quality_first": "..."}, "why": "..."}.
    The analyst's own value is preserved as analyst_<field>; the ruling id is attached.
    An override that matches no shown row is a warning, so a renamed row cannot silently drop a ruling.
    """
    for ov in overrides:
        hits = [r for r in rows if not r.get("re_attributed") and
                all(r.get(k) == (qualify_d_numbers(v, r["skill"]) if k == "lens_or_step" else v)
                    for k, v in ov["match"].items())]
        if not hits:
            warnings.append("override %s matched no row (%s)" % (ov.get("id", "?"), ov["match"]))
            continue
        for r in hits:
            for field, value in ov.get("set", {}).items():
                if field == "calibration_rulings":
                    continue
                if field in r:
                    r.setdefault("analyst_" + field, r[field])  # keep the analyst's own text once
                r[field] = value
            if ov.get("id", "?") not in r["calibration_rulings"]:
                r["calibration_rulings"].append(ov.get("id", "?"))
            r["calibration_note"] = ov.get("why", "")


def load_rulings(path: pathlib.Path):
    """calibration-overrides.json - a dict of lists, or the older bare list of overrides."""
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return {"overrides": data}
    return data


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--wave1", default="/tmp/sdk-model-effort/wave1")
    ap.add_argument("--wave2", default="/tmp/sdk-model-effort/wave2")
    a = ap.parse_args(argv)
    w1, w2 = pathlib.Path(a.wave1), pathlib.Path(a.wave2)
    w2.mkdir(parents=True, exist_ok=True)
    warnings, sources, all_rows = [], [], []
    for report in sorted(w1.glob("*.md")):
        text, rows, blocks, skipped = load_rows(report, warnings)
        if not rows:
            sources.append({"report": report.name, "json_blocks": blocks, "rows": 0,
                            "sha256": hashlib.sha256(report.read_bytes()).hexdigest()[:12],
                            "note": "no row objects (cross-cutting report)" if not blocks else "json block holds no rows"})
            continue
        recs = normalize(rows, text, report, warnings)
        all_rows.extend(recs)
        sources.append({"report": report.name, "json_blocks": blocks, "rows": len(recs),
                        "rides_parent": sum(r["rides_parent"] for r in recs),
                        "no_unit": sum(r["no_unit"] for r in recs),
                        "sha256": hashlib.sha256(report.read_bytes()).hexdigest()[:12]})
    missing = [s for s in SKILL_ORDER if s not in {r["skill"] for r in all_rows}]
    for s in missing:
        warnings.append("no rows for %s (its Wave 1 report has not landed)" % s)
    rulings = load_rulings(w2 / "calibration-overrides.json")
    if not rulings:
        warnings.append("no calibration-overrides.json found; cells are the analysts' own values")
    apply_evidence_fixes(all_rows, rulings.get("evidence_fixes", []), warnings)
    apply_re_attribution(all_rows, rulings.get("re_attribution", []), warnings)
    add_rows(all_rows, rulings.get("added_rows", []), warnings)
    apply_overrides(all_rows, rulings.get("overrides", []), warnings)
    payload = {
        "generated_at": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "ladder": {"economy": "the cheap-tier alias (today `sonnet` in a brief -> omp `@smol`)",
                   "standard": "`inherit`, the session's model", "step-up": "one model step up (`<model>+1`; written `frontier` in the six earlier reports)"},
        "efforts": list(EFFORTS),
        "sources": sources,
        "warnings": warnings,
        "rows": all_rows,
    }
    (w2 / "matrix.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (w2 / "matrix.md").write_text(render_markdown(all_rows, sources, warnings), encoding="utf-8")
    (w2 / "appendix-c.md").write_text(render_appendix_c(all_rows, sources), encoding="utf-8")
    print("wrote %s, %s, %s" % (w2 / "matrix.json", w2 / "matrix.md", w2 / "appendix-c.md"))
    per_skill = {}
    for r in all_rows:
        per_skill.setdefault(r["skill"], []).append(r)
    total_shown = 0
    for s in [x for x in SKILL_ORDER if x in per_skill] + sorted(x for x in per_skill if x not in SKILL_ORDER):
        rs = per_skill[s]
        shown = sum(1 for r in rs if not r["rides_parent"] and not r["no_unit"] and not r["re_attributed"])
        total_shown += shown
        print("  %-13s rows=%2d  shown=%2d  rides=%d  none=%d  re-attributed=%d  added=%d" % (
            s, len(rs), shown, sum(r["rides_parent"] for r in rs), sum(r["no_unit"] for r in rs),
            sum(r["re_attributed"] for r in rs), sum(1 for r in rs if r["added_by"])))
    print("  total rows=%d shown=%d" % (len(all_rows), total_shown))
    for s in sources:
        if not s["rows"]:
            print("  %-13s (no rows: %s)" % (s["report"], s.get("note", "")))
    for w in warnings:
        print("  WARN " + w)
    dropped = sum(1 for r in all_rows if not r["rides_parent"] and not r["no_unit"] and not r["re_attributed"]
                  and (not r["recommended_model_step"] or not r["recommended_effort"]))
    return 2 if dropped else 0


if __name__ == "__main__":
    sys.exit(main())
