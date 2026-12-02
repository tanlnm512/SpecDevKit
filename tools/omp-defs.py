#!/usr/bin/env python3
"""Generate omp task-agent defs from harness-neutral agent briefs.

Shared, skill-agnostic tool: every skill under skills/<name>/agents/*.md
that carries Claude-style frontmatter (name/description/tools/model/
model-step/effort) gets an omp-frontmatter twin, derived by parsing that
frontmatter directly. No per-skill or per-role table lives in this
script — adding a second skill's roles needs no edit here, only a new
`agents/` dir under that skill following the same frontmatter shape.

omp (Oh My Pi) discovers task agents only from .omp/agents dirs — it
intentionally skips ~/.claude/agents — and its tool registry uses
lowercase names, so the Claude frontmatter cannot be copied as-is. The
brief bodies are shared verbatim with the source agents/*.md files; only
the frontmatter is regenerated here, making these derived
regenerate-only artifacts (same anti-drift shape as checklist.md),
never hand-edited. Shared prose a role brief points at lives in the
skill's protocol/ dir, never agents/ — every agents/*.md is a role.

Frontmatter derivation (from each source file's own Claude-style block):
- name/description: copied as-is (description folded to one line —
  safest across frontmatter parsers).
- tools: parsed from the source `tools:` comma list, mapped
  Read/Grep/Glob/Bash/Write/Edit -> lowercase, WebSearch -> web_search;
  Skill/WebFetch/NotebookEdit have no omp tool and are dropped (skills
  load via read skill://…, URLs via read, notebooks have no omp editor).
- model / model-step: read through the kit's brief grammar
  (tools/brief_grammar.py — the allow-lists live there, once).
  `model: inherit` (or absent) => omitted (omp inherits the parent
  session's model, matching Claude's `model: inherit` semantics).
  `model: sonnet` is the source brief's own signal that this role is a
  deliberate cost-downgrade from the flagship default — ported to omp's
  built-in `@smol` role alias (models.md "Role aliases and settings"),
  the one documented cheap/fast tier every install gets with zero config.
  `model-step: step-up` beside `model: inherit` — the role is asked for
  one model step above the brief's own model — is ported to omp's
  built-in `@slow` role alias: a comprehensive role, not a guaranteed
  step up. Tiering stays data-driven — a new skill's steps carry over
  with no edit to this file — but a value outside the grammar is
  refused before any write, naming the file and the token: never
  guessed into a tier (the old catch-all read any non-`inherit` value
  as cheap, turning a mistyped step-up into a step down). `@`-prefixed
  values must be quoted in YAML.
- effort: `effort: low | medium | high` -> `thinking-level: <same>`;
  absent -> omitted. An unknown value is refused, not dropped.

Stale-output scoping: regenerating one skill's defs must never delete
another skill's files in a shared --out dir (~/.omp/agent/agents is
exactly that — omp agent unpacks and hand-added defs share it with every
synced skill). Ownership is proven, not guessed: each skill writes a
per-skill manifest (.spec-dev-kit-omp-defs-<skill>, name -> sha256 of
what it generated) next to its output, and stale removal deletes only
manifest-listed files whose content still matches that hash. A foreign
file — even one named like this skill's roles — is never touched, and a
generated file edited since generation is kept with a loud note. A
missing manifest (first run into a fresh root) skips stale removal
entirely: nothing is deleted that this tool cannot prove it made.

Where the grammar gate sits: in the staging loop below, ahead of the
first write. sync.sh runs this render unconditionally in its preflight,
so one refused token stops the whole sync ("PREFLIGHT FAILED — nothing
was written") before the byte-copy installs (Claude, agy), which have
no generator of their own to refuse.

The same manifest gates writes, through the shared ownership planner
(tools/ownership.py): a role destination is replaced only when its
current hash is recorded there, and output is staged before the first
write, each file landing via a destination-local temp replaced
atomically. A foreign file at a role name — byte-different or even
byte-identical, with or without a manifest — is refused with a nonzero
exit and nothing written: never clobbered, never silently adopted. A
role proven by a sibling kit skill's manifest is taken over and struck
from that manifest.

Run by tools/sync.sh; standalone:

    tools/omp-defs.py --skill-dir skills/spec-design --out ~/.omp/agent/agents
"""
import hashlib
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_grammar
import ownership

TOOL_MAP = {
    "read": "read",
    "grep": "grep",
    "glob": "glob",
    "bash": "bash",
    "write": "write",
    "edit": "edit",
    "websearch": "web_search",
}

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def parse(source: Path):
    """Return (name, one-line description, {model,model-step,tools,effort}
    -> raw value, body) from a Claude-style frontmatter block. Total on
    a brief's grammar — a value outside the allow-list is returned as
    written, for the staging loop's gate to refuse — and exits only on
    a brief with no frontmatter or no name/description."""
    text = source.read_text()
    m = FM.match(text)
    if not m:
        sys.exit(f"{source}: no frontmatter")
    name = None
    desc = None
    folded = False
    fields = {}
    for line in m.group(1).splitlines():
        top_level = bool(line) and line[0] not in (" ", "\t")
        if name is None and line.startswith("name:"):
            name = line[len("name:"):].strip()
        elif desc is None and line.startswith("description:"):
            desc = line[len("description:"):].strip()
            folded = bool(desc) and desc[0] in ">|"
            if folded:
                desc = ""
        elif folded and line[:1] in (" ", "\t") and line.strip():
            desc = f"{desc} {line.strip()}".strip()
        elif top_level:
            folded = False
            key, _, val = line.partition(":")
            if key in brief_grammar.KEYS or key == "tools":
                fields[key] = val.strip()
    if not name or not desc:
        sys.exit(f"{source}: missing name/description")
    return name, " ".join(desc.split()), fields, text[m.end():]


def omp_tools(claude_tools: str) -> str:
    names = [t.strip().lower() for t in claude_tools.split(",") if t.strip()]
    return ", ".join(TOOL_MAP[n] for n in names if n in TOOL_MAP)


def render(name: str, desc: str, fields: dict, body: str) -> str:
    """One omp def from fields parse() returned and brief_grammar.check()
    passed: the step and the effort are read off the brief, never
    inferred from anything else."""
    fm = [f"name: {name}", "description: '" + desc.replace("'", "''") + "'"]
    step = brief_grammar.step_of(fields)
    if step != "standard":  # a standard role inherits: omp needs no line
        fm.append('model: "@smol"' if step == "economy" else 'model: "@slow"')
    tools = fields.get("tools")
    if tools:
        mapped = omp_tools(tools)
        if mapped:
            fm.append(f"tools: {mapped}")
    effort = brief_grammar.effort_of(fields)
    if effort:
        fm.append(f"thinking-level: {effort}")
    return "---\n" + "\n".join(fm) + "\n---\n" + body


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_path_for(out: Path, skill_dir: Path) -> Path:
    """The skill's own provenance manifest inside the shared --out dir —
    a hidden, non-.md file, inert to every harness that scans the dir."""
    return out / f".spec-dev-kit-omp-defs-{skill_dir.name}"


def sibling_manifests(out: Path, own: Path) -> list:
    """Other kit skills' provenance manifests in the shared --out dir."""
    return sorted(m for m in out.glob(".spec-dev-kit-omp-defs-*")
                  if m != own and not m.name.endswith(".tmp"))


def write_ledger(path: Path, entries: dict) -> None:
    lines = sorted(f"{sha} {name}" for name, sha in entries.items())
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text("\n".join(lines) + ("\n" if lines else ""))
    os.replace(tmp, path)


def write_manifest(path: Path, out: Path, names: set) -> None:
    write_ledger(path, {n: file_sha(out / n) for n in names})


def release_from_siblings(siblings: list, taken: dict) -> None:
    """Strike each taken-over role from the sibling manifest that proved
    it, so that skill's stale removal never deletes the new owner's file."""
    for m in siblings:
        entries = ownership.read_ledger(m)
        kept = {n: s for n, s in entries.items() if taken.get(n) != s}
        if kept != entries:
            write_ledger(m, kept)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    skill_dir = out = only = None
    for i, a in enumerate(argv):
        if a == "--skill-dir" and i + 1 < len(argv):
            skill_dir = Path(argv[i + 1])
        elif a == "--out" and i + 1 < len(argv):
            out = Path(argv[i + 1])
        elif a == "--only" and i + 1 < len(argv):
            only = {s for s in argv[i + 1].split(",") if s}
    if skill_dir is None or out is None:
        sys.exit("usage: omp-defs.py --skill-dir <skill dir> --out <dir> "
                 "[--only a.md,b.md]")
    agents = skill_dir / "agents"
    if not agents.is_dir():
        sys.exit(f"{agents}: no agents/ dir")
    sources = sorted(p for p in agents.glob("*.md")
                     if only is None or p.name in only)
    mpath = manifest_path_for(out, skill_dir)

    stage = Path(tempfile.mkdtemp(prefix="omp-defs-stage-"))
    try:
        # Full render into staging before the first destination write: a
        # bad role aborts with --out untouched.
        rendered = {}
        for source in sources:
            name, desc, fields, body = parse(source)
            # The grammar gate, ahead of the first write: an off-grammar
            # token exits non-zero naming the file, which sync.sh's
            # preflight turns into "PREFLIGHT FAILED — nothing was
            # written" — also for the byte-copy targets that have no
            # gate of their own.
            brief_grammar.check(fields, source)
            rendered[source.name] = (name, render(name, desc, fields, body))
            (stage / source.name).write_text(rendered[source.name][1])

        # The per-skill manifest is the provenance ledger: a destination
        # may be replaced only when its current hash is recorded there.
        # Anything else at a role name is foreign — refused before any
        # write, never clobbered, never silently adopted. A sibling kit
        # skill's manifest also proves a role, which moves between skills
        # when the archetypes a span ships change.
        try:
            prev = ownership.read_ledger(mpath)
            siblings = sibling_manifests(out, mpath)
            planned, refused = [], []
            for fname in sorted(rendered):
                d = ownership.plan_file(stage / fname, out / fname,
                                        name=fname,
                                        ledger_file=[mpath, *siblings])
                (refused if d.kind == ownership.REFUSE else planned).append(
                    (d, fname))
        except (ValueError, OSError) as e:
            print(f"ERROR {e}", file=sys.stderr)
            return 2
        if refused:
            for _, fname in refused:
                print(f"REFUSE {out / fname} — foreign file (differs from "
                      f"generated, not a prior deploy); resolve manually")
            return 1

        taken = {fname: d.dest_sha for d, fname in planned
                 if d.dest_sha is not None and prev.get(fname) != d.dest_sha}
        out.mkdir(parents=True, exist_ok=True)
        for d, fname in planned:
            if d.kind == ownership.UNCHANGED:
                continue
            tmp = out / f".{fname}.tmp"
            tmp.write_text(rendered[fname][1])
            tmp.replace(out / fname)
            print(f"omp def {rendered[fname][0]}")

        keep = set(rendered)
        for name in sorted(prev.keys() - keep):
            stale = out / name
            if not stale.is_file():
                continue
            if file_sha(stale) != prev[name]:
                print(f"omp def kept {name} — changed since generation; "
                      f"remove manually if stale")
                continue
            stale.unlink()
            print(f"omp def removed {name}")
        if not prev and keep:
            print(f"omp def stale-check skipped — no provenance manifest in "
                  f"{out} (first run establishes it; delete renamed roles' "
                  f"old files manually this once)")
        write_manifest(mpath, out, keep)
        release_from_siblings(siblings, taken)
        return 0
    finally:
        shutil.rmtree(stage, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
