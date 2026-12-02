#!/usr/bin/env python3
"""census_diff.py — diff the Wave 2 census against the Wave 1 analysts' scored units.

Stdlib only. Re-runnable unchanged: it reads whatever
`<wave1-dir>/spec-*.md` exist at run time. A report that does not exist
yet, or exists with no ```json rows yet, is reported as ABSENT for the
run and its census rows as UNPROVEN — never as MISSING, never as an error.
Non-row JSON blocks (dicts without skill/unit/lens_or_step) and
unparseable blocks are skipped and counted.

Matching
--------
Rows are bucketed by (skill, unit). Inside a bucket every census row is
scored against every Wave 1 row's `lens_or_step`:

  exact 1.0 · substring 0.95 (the shorter label must still carry a content
  token and not be far shorter than the other) · otherwise
  0.7·containment + 0.3·Jaccard over content tokens, where a token is a
  lower-cased word with a light stem (plurals, -ing, -ed), function and
  domain-generic words (lens, step, mode, spawn, …) are dropped, two tokens
  match on equality or a ≥4-char prefix (grill/grilling, review/reviewer),
  and each token is weighted by inverse document frequency across the
  skill's census rows (a distinctive token outranks a common one). A shared
  contiguous content bigram (a kit phrase split by dropped stopwords, e.g.
  "draft … intent") raises the score to 0.40/0.60/0.80 for 1/2/3+ bigrams.

A census row is COVERED when its best Wave 1 row scores ≥ --min (WEAK when
also < --weak). A Wave 1 label with no content token left ("lens") is the
unit's generic name: it covers, flagged GENERIC, only the census row that
carries that word and is the shortest such row. One Wave 1 row may cover
several census rows (analysts merge steps); the merges are listed. A Wave 1
row that covers nothing is EXTRA, with its nearest census rows as hints
(same skill first, then cross-skill) — or, when its best match is a census
`never` row, listed under NEVER: a unit the kit cannot spawn from that
skill, scored anyway.

usage: python3 census_diff.py [--census PATH] [--wave1-dir DIR] [--min S] [--weak S] [--skill NAME]
"""
import argparse
import glob
import json
import math
import os
import re
import sys
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CENSUS = os.path.join(HERE, "census.json")
DEFAULT_WAVE1 = "/tmp/sdk-model-effort/wave1"
SKILL_ORDER = ["spec-discover", "spec-define", "spec-design", "spec-build",
               "spec-review", "spec-ship", "spec-release"]
BIGRAM_BONUS = (0.40, 0.60, 0.80)   # 1 / 2 / 3+ shared content bigrams
HEAD_BONUS = 0.55                   # both labels open with the same head noun
GENERIC_SCORE = 0.50

STOPWORDS = set("""the a an of and or to in on at by for with from into per up out over under
its as is are be am was were been do does did no not this that these those it they them their
else ever own each every any all only then than so if when where which who whom how what
lens lenses mode modes spawn spawns spawned spawning agent agents
step steps stage stages orchestrator orchestrators session sessions
py md sh json dir name spec specs script scripts re o r s""".split())

FENCE_RE = re.compile(r"```json[ \t]*\r?\n(.*?)```", re.S)
VOWELS = set("aeiou")


# ---------------------------------------------------------------- tokens
def _words(text):
    return [w for w in re.split(r"[^a-z0-9]+", text.lower()) if w]


def _stem(w):
    """Light stem: plurals, -ing, -ed with the usual e/doubling restores.

    rounds→round, closures→closure, rules→rule, ruling→rule, writing→write,
    grilling→grill, routed→route; keeps status, process, synthesis.
    """
    if w.isdigit() or len(w) < 4:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ied") and len(w) > 4:
        return w[:-3] + "y"                        # verified→verify, replied→reply
    if w.endswith("sses"):
        return w[:-2]
    if w.endswith(("ches", "shes")) or (w.endswith("es") and len(w) > 4 and w[-3] in "xz"):
        w = w[:-2]                                 # fixes→fix, watches→watch
    if w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    for suf in ("ing", "ed"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            base = w[:-len(suf)]
            if len(base) >= 3 and base[-1] == base[-2] and base[-1] not in VOWELS:
                return base[:-1]                      # running→run, grilling→grill
            if (len(base) >= 3 and base[-1] not in VOWELS and base[-1] not in "wxy"
                    and base[-2] in VOWELS and base[-3] not in VOWELS):
                return base + "e"                     # ruling→rule, writing→write
            return base
    return w


def _content(text):
    """Ordered content tokens: lower-case words, stemmed, function/domain words dropped."""
    return [_stem(w) for w in _words(text)
            if w not in STOPWORDS and not (len(w) == 1 and w.isalpha())]


def generic_label(text):
    """True when a label has no content token left (e.g. 'lens', 'step 2')."""
    return not _content(text)


def _token_match(a, b):
    """a ~ b: equal, one a ≥4-char prefix of the other (review/reviewer), or two long
    words sharing a ≥6-char prefix (verify/verification, validate/validation)."""
    if a == b:
        return True
    shorter, longer = (a, b) if len(a) <= len(b) else (b, a)
    if len(shorter) >= 4 and longer.startswith(shorter):
        return True
    if len(shorter) >= 6:
        common = 0
        for x, y in zip(shorter, longer):
            if x != y:
                break
            common += 1
        return common >= 6
    return False


def _head_match(sa, sb):
    """Both labels open with the same alphabetic head noun (constitution … / constitution …)."""
    return (sa and sb and len(sa[0]) >= 4 and len(sb[0]) >= 4
            and sa[0].isalpha() and sb[0].isalpha() and _token_match(sa[0], sb[0]))


def _bigrams(seq):
    return {(seq[i], seq[i + 1]) for i in range(len(seq) - 1)}


def _match(a, b, weight, default_w):
    """Weighted one-to-one token matches between two token sequences → (matched weight, n).

    A pair counts as the SMALLER of its two weights, so the matched weight can
    never exceed either side's total; tokens the census never uses take the
    maximum idf weight (a label full of them is less likely to be the same thing).
    """
    used, total, n = set(), 0.0, 0

    def w(t):
        return weight.get(t, default_w)

    for x in sorted(a, key=lambda t: -w(t)):
        for y in b:
            if y not in used and _token_match(x, y):
                used.add(y)
                total += min(w(x), w(y))
                n += 1
                break
    return total, n


def score(a, b, weight=None, default_w=1.0):
    """Fuzzy score in [0, 1] between two lens_or_step strings (see module docstring)."""
    weight = weight or {}
    na, nb = " ".join(_words(a)), " ".join(_words(b))
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    sa, sb = _content(a), _content(b)
    if not sa or not sb:
        return 0.0
    if (na in nb or nb in na) and len(max(sa, sb, key=len)) <= 2 * min(len(sa), len(sb)) + 1:
        return 0.95
    matched, _ = _match(sa, sb, weight, default_w)
    n_big = len(_bigrams(sa) & _bigrams(sb))
    if matched == 0.0 and n_big == 0:
        return 0.0
    wa = sum(weight.get(t, default_w) for t in sa)
    wb = sum(weight.get(t, default_w) for t in sb)
    containment = matched / float(min(wa, wb)) if min(wa, wb) else 0.0
    jaccard = matched / float(wa + wb - matched) if (wa + wb - matched) else 0.0
    base = 0.7 * containment + 0.3 * jaccard
    if n_big:
        base = max(base, BIGRAM_BONUS[min(n_big, 3) - 1])
    if _head_match(sa, sb):
        base = max(base, HEAD_BONUS)
    return round(min(base, 1.0), 3)


def idf_weights(rows):
    """(token → ln(1 + N/df), default weight) over the content tokens of the given census rows."""
    sets = [set(_content(r["lens_or_step"])) for r in rows]
    n, df = len(sets), defaultdict(int)
    for toks in sets:
        for t in toks:
            df[t] += 1
    return ({t: math.log(1.0 + n / float(d)) for t, d in df.items()},
            math.log(1.0 + n) if n else 1.0)


# ---------------------------------------------------------------- loading
def load_census(path):
    with open(path, encoding="utf-8") as fh:
        rows = json.load(fh)
    if not isinstance(rows, list):
        sys.exit("census %s: expected a JSON array" % path)
    for r in rows:
        for k in ("skill", "unit", "lens_or_step"):
            if k not in r:
                sys.exit("census %s: a row lacks %r" % (path, k))
    return rows


def load_wave1(dirpath):
    """Return (rows, report_summary, skipped). rows carry _id = '<report>#<k>' (0-based list index)."""
    rows, summary, skipped = [], OrderedDict(), []
    files = sorted(glob.glob(os.path.join(dirpath, "spec-*.md")))
    for f in files:
        stem = os.path.basename(f)
        with open(f, encoding="utf-8") as fh:
            text = fh.read()
        blocks = FENCE_RE.findall(text)
        kept = 0
        for bi, block in enumerate(blocks):
            try:
                data = json.loads(block)
            except ValueError as e:
                skipped.append("%s block %d: unparseable JSON (%s)" % (stem, bi, str(e)[:60]))
                continue
            items = data if isinstance(data, list) else [data]
            for item in items:
                if isinstance(item, dict) and all(k in item for k in ("skill", "unit", "lens_or_step")):
                    row = dict(item)
                    row["_id"] = "%s#%d" % (stem, kept)
                    row["_report"] = stem
                    rows.append(row)
                    kept += 1
                else:
                    shape = ("list" if isinstance(data, list)
                             else "dict with keys " + ",".join(list(item)[:3]) if isinstance(item, dict)
                             else type(item).__name__)
                    skipped.append("%s block %d: non-row (%s) skipped" % (stem, bi, shape))
        summary[stem] = kept
    return rows, summary, skipped


def is_never(row):
    return str(row.get("spawned_by", "")).startswith("never")


def kind(row):
    return "never" if is_never(row) else ("step" if row["unit"] == "orchestrator" else "role")


# ---------------------------------------------------------------- diff
def diff(census, wave1, min_score, weak_score):
    c_buckets, w_buckets = defaultdict(list), defaultdict(list)
    for r in census:
        c_buckets[(r["skill"], r["unit"])].append(r)
    for r in wave1:
        w_buckets[(r.get("skill"), r.get("unit"))].append(r)
    weights = {s: idf_weights([r for r in census if r["skill"] == s and not is_never(r)])
               for s in {r["skill"] for r in census}}

    per_skill = OrderedDict()
    skills = [s for s in SKILL_ORDER if any(r["skill"] == s for r in census)] + sorted(
        {r["skill"] for r in census} - set(SKILL_ORDER))
    for skill in skills:
        c_rows = [r for r in census if r["skill"] == skill]
        w_rows = [r for r in wave1 if r.get("skill") == skill]
        wt, dw = weights.get(skill, ({}, 1.0))
        entry = {"skill": skill, "census": c_rows, "wave1": w_rows,
                 "report": next(iter({r["_report"] for r in w_rows}), None),
                 "absent": not w_rows, "covered": [], "missing": [], "extra": [],
                 "never_scored": [], "unproven": [], "merges": []}
        per_skill[skill] = entry
        if entry["absent"]:
            entry["unproven"] = c_rows
            continue
        covers = defaultdict(list)   # wave1 id → census rows whose best match it is

        for (sk, unit), rows in c_buckets.items():
            if sk != skill:
                continue
            cands = w_buckets.get((skill, unit), [])
            if not cands:
                for c in rows:
                    if not is_never(c):
                        near = sorted(((score(c["lens_or_step"], w["lens_or_step"], wt, dw), w) for w in w_rows),
                                      key=lambda t: -t[0])
                        entry["missing"].append((c, [(s, w) for s, w in near[:1] if s >= 0.1]))
                continue
            generic_left = [w for w in cands if generic_label(w["lens_or_step"])]
            for c in rows:
                if is_never(c):
                    continue
                scored = sorted(((score(c["lens_or_step"], w["lens_or_step"], wt, dw), w) for w in cands
                                 if not generic_label(w["lens_or_step"])),
                                key=lambda t: (-t[0], cands.index(t[1])))
                best_s, best_w = scored[0] if scored else (0.0, None)
                if best_w is not None and best_s >= min_score:
                    entry["covered"].append((c, best_w, best_s, "WEAK" if best_s < weak_score else ""))
                    covers[best_w["_id"]].append(c)
                    continue
                # a label with no content token is the unit's generic name: it
                # covers the shortest census row that carries it as a word — once
                words = set(_words(c["lens_or_step"]))
                named = [w for w in generic_left if set(_words(w["lens_or_step"])) <= words]
                if named:
                    w = min(named, key=lambda w: len(_content(w["lens_or_step"])))
                    generic_left.remove(w)
                    entry["covered"].append((c, w, GENERIC_SCORE, "GENERIC"))
                    covers[w["_id"]].append(c)
                    continue
                near = [(s, w) for s, w in scored if s >= 0.1][:1]
                entry["missing"].append((c, near))

        # Wave 1 rows that cover nothing are EXTRA (or NEVER-matched)
        for w in w_rows:
            bucket = c_buckets.get((skill, w["unit"]), [])
            if w["_id"] in covers or any(
                    not generic_label(w["lens_or_step"])
                    and score(c["lens_or_step"], w["lens_or_step"], wt, dw) >= min_score
                    for c in bucket if not is_never(c)):
                continue
            nv = sorted(((score(c["lens_or_step"], w["lens_or_step"], wt, dw), c) for c in bucket if is_never(c)),
                        key=lambda t: -t[0])
            if nv and nv[0][0] >= min_score:
                entry["never_scored"].append((w, nv[0][1], nv[0][0]))
                continue
            hints = []
            same = sorted(((score(c["lens_or_step"], w["lens_or_step"], wt, dw), c) for c in census
                           if not is_never(c) and c["skill"] == skill),
                          key=lambda t: (-t[0], t[1]["unit"], t[1]["lens_or_step"]))
            cross = sorted(((score(c["lens_or_step"], w["lens_or_step"], wt, dw), c) for c in census
                            if not is_never(c) and c["skill"] != skill),
                           key=lambda t: (-t[0], t[1]["skill"], t[1]["unit"], t[1]["lens_or_step"]))
            if same and same[0][0] >= 0.1:
                hints.append(("same skill, %s%s" % ("this unit" if same[0][1]["unit"] == w["unit"] else "other unit",
                                                    "" if same[0][0] >= min_score else " — below threshold"),
                              same[0][1], same[0][0]))
            if cross and cross[0][0] >= min_score:
                hints.append(("other skill", cross[0][1], cross[0][0]))
            entry["extra"].append((w, hints))

        for wid, rows_ in covers.items():
            if len(rows_) > 1:
                entry["merges"].append((wid, rows_))
    return per_skill


# ---------------------------------------------------------------- printing
def q(s):
    return '"%s"' % s


def _counts(rows):
    d = defaultdict(int)
    for r in rows:
        d[kind(r)] += 1
    return d


def print_report(census, wave1, summary, skipped, per_skill, args):
    out = sys.stdout
    nc_all = _counts(census)
    present = {s: n for s, n in summary.items()}
    absent = [s for s in SKILL_ORDER if present.get(s + ".md", 0) == 0 and any(r["skill"] == s for r in census)]
    out.write("census_diff.py — Wave 2 census vs Wave 1 analysts' rows\n")
    out.write("census: %s (%d rows: %d role×lens units, %d orchestrator steps, %d never-rows)\n"
              % (args.census, len(census), nc_all["role"], nc_all["step"], nc_all["never"]))
    out.write("wave1 dir: %s — reports: %s\n" % (
        args.wave1_dir, "; ".join("%s (%d rows)" % (s, n) for s, n in summary.items()) or "none"))
    out.write("ABSENT for this run — no report, or a report with no ```json rows yet (census rows there "
              "are UNPROVEN, not MISSING): %s\n" % (", ".join(s + ".md" for s in absent) or "none"))
    if skipped:
        out.write("skipped blocks: %s\n" % "; ".join(skipped))
    out.write("matching: (skill, unit) buckets; lens_or_step fuzzy score = exact 1.0 / substring 0.95 / "
              "0.7·containment + 0.3·Jaccard over idf-weighted content tokens (function and domain-generic "
              "words dropped, light stemming, tokens match on equality or ≥4-char prefix), raised to "
              "0.40/0.60/0.80 on 1/2/3+ shared content bigrams, and to 0.55 when both labels open with the same "
              "head noun; COVERED if ≥ %.2f (WEAK if < %.2f; "
              "GENERIC = Wave 1 label with no content word, covering the census row that carries it); "
              "one Wave 1 row may cover several census rows\n" % (args.min, args.weak))
    out.write("#k = 0-based index of the row in that report's ```json list. [role] = agent spawn unit, "
              "[step] = orchestrator-session step, [never] = census row the kit cannot spawn from this skill. "
              "(optional) = gated spawn/step (not on the default full-tier / standard-effort / full-mode / "
              "fresh-run path).\n")

    tot = dict(covered=0, weak=0, generic=0, missing=0, extra=0, never=0, unproven=0, w1=0)
    for skill, e in per_skill.items():
        nc = _counts(e["census"])
        out.write("\n== %s  (census: %d role rows, %d steps, %d never | wave1: %s)\n" % (
            skill, nc["role"], nc["step"], nc["never"],
            ("ABSENT" if e["absent"] else "%d rows in %s" % (len(e["wave1"]), e["report"]))))
        if e["absent"]:
            out.write("UNPROVEN (%d) — no Wave 1 report to diff against:\n" % len(e["unproven"]))
            for c in e["unproven"]:
                out.write("  [%s] %-15s %s%s\n" % (kind(c), c["unit"], q(c["lens_or_step"]),
                                                   "  (optional)" if c.get("optional") else ""))
            tot["unproven"] += len(e["unproven"])
            continue
        tot["w1"] += len(e["wave1"])
        out.write("COVERED (%d)\n" % len(e["covered"]))
        for c, w, s, flag in sorted(e["covered"], key=lambda t: (kind(t[0]) != "role", t[0]["unit"], -t[2])):
            note = {"WEAK": "  WEAK", "GENERIC": "  GENERIC (Wave 1 label carries only the unit's generic name)"}.get(flag, "")
            out.write("  [%s] %-15s %s\n      %.2f%s  ← %s  %s %s\n" % (
                kind(c), c["unit"], q(c["lens_or_step"]), s, note, w["_id"], w["unit"], q(w["lens_or_step"])))
            tot["weak"] += flag == "WEAK"
            tot["generic"] += flag == "GENERIC"
        tot["covered"] += len(e["covered"])
        out.write("MISSING (%d)\n" % len(e["missing"]))
        for c, near in sorted(e["missing"], key=lambda t: (kind(t[0]) != "role", t[0]["unit"])):
            out.write("  [%s] %-15s %s%s\n" % (kind(c), c["unit"], q(c["lens_or_step"]),
                                               "  (optional)" if c.get("optional") else ""))
            for s, w in near:
                out.write("      nearest below threshold: %.2f  %s %s %s%s\n" % (
                    s, w["_id"], w["unit"], q(w["lens_or_step"]),
                    "  (other unit — merged into an orchestrator step?)" if w["unit"] != c["unit"] else ""))
        tot["missing"] += len(e["missing"])
        out.write("EXTRA (%d) — Wave 1 rows matching no census row\n" % len(e["extra"]))
        for w, hints in e["extra"]:
            out.write("  %s  %-15s %s\n" % (w["_id"], w["unit"], q(w["lens_or_step"])))
            if hints:
                for label, c, s in hints:
                    out.write("      nearest census (%s): [%s] %s/%s %s (%.2f)\n" % (
                        label, kind(c), c["skill"], c["unit"], q(c["lens_or_step"]), s))
            else:
                out.write("      nearest census: none above 0.10 — no counterpart in the kit's surface\n")
        tot["extra"] += len(e["extra"])
        if e["never_scored"]:
            out.write("NEVER (%d) — Wave 1 rows scoring a unit the kit cannot spawn from this skill\n" % len(e["never_scored"]))
            for w, c, s in e["never_scored"]:
                out.write("  %s  %s  %.2f  ← census never-row: %s\n" % (w["_id"], q(w["lens_or_step"]), s, q(c["lens_or_step"])))
            tot["never"] += len(e["never_scored"])
        if e["merges"]:
            out.write("MERGED COVERAGE — one Wave 1 row is the best match of several census rows:\n")
            for wid, rows_ in e["merges"]:
                out.write("  %s covers %d: %s\n" % (wid, len(rows_), "; ".join(q(r["lens_or_step"])[:72] for r in rows_)))

    out.write("\nTOTALS  covered %d (WEAK %d, GENERIC %d) | missing %d | extra %d | never-scored %d | "
              "unproven %d | wave1 rows %d\n" % (
                  tot["covered"], tot["weak"], tot["generic"], tot["missing"], tot["extra"], tot["never"],
                  tot["unproven"], tot["w1"]))
    proven = tot["covered"] + tot["missing"]
    if proven:
        out.write("coverage over census rows with a Wave 1 report: %d/%d = %.0f%%  "
                  "(role×lens units: see per-skill COVERED/MISSING [role] lines)\n" % (
                      tot["covered"], proven, 100.0 * tot["covered"] / proven))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--census", default=DEFAULT_CENSUS)
    ap.add_argument("--wave1-dir", default=DEFAULT_WAVE1)
    ap.add_argument("--min", type=float, default=0.34, help="COVERED threshold (default 0.34)")
    ap.add_argument("--weak", type=float, default=0.50, help="WEAK marker threshold (default 0.50)")
    ap.add_argument("--skill", default=None, help="restrict to one skill")
    args = ap.parse_args()
    if not os.path.isfile(args.census):
        sys.exit("census not found: %s" % args.census)
    census = load_census(args.census)
    if args.skill:
        census = [r for r in census if r["skill"] == args.skill]
    if not os.path.isdir(args.wave1_dir):
        sys.exit("wave1 dir not found: %s" % args.wave1_dir)
    wave1, summary, skipped = load_wave1(args.wave1_dir)
    if args.skill:
        wave1 = [r for r in wave1 if r.get("skill") == args.skill]
    per_skill = diff(census, wave1, args.min, args.weak)
    print_report(census, wave1, summary, skipped, per_skill, args)


if __name__ == "__main__":
    main()
