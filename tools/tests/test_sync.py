"""Tests for tools/sync.sh — the shared installer's safety behavior.

sync.sh installs into real dotfile roots, so these tests never run it
against the live HOME: each test builds a bounded repo fixture (the
files sync.sh actually consumes — SYNC_CORPUS below) in a temp dir and
points HOME at a fresh temp dir, then exercises the provenance
guarantees against the copy — fresh install, idempotence, foreign-file
refusal (skills trees and command roots), stale-own cleanup via the
ledger, absent-harness skips, version-drift detection, zero-write
on a late collision (the all-root preflight), the no-write
--dry-run/--check modes, the retired-skills sweep:
a listed skill whose master is gone is removed from every install root
on ledger proof alone, foreign files in its paths refused, and the
approval-guard install: generated, ledgered, recommended and never
registered.
"""
import hashlib
import io
import multiprocessing
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LEDGER = ".spec-dev-kit-deployed"

# Bounded corpus: exactly what sync.sh consumes, so a run costs spawns
# not bytes. Covers the invoked tools; the skills' consumable surfaces
# (tree files the tests reference, command routers and bare-name claims,
# one uniquely-named role brief per skill, since the def roots refuse a
# second claimant of a name); the kit-rules surfaces sync refreshes and
# drift-checks; the shared-core master whose closure parity refresh
# regenerates replica views from; and the committed root personas the
# verify pass byte-compares. Behavior fidelity is per-file; corpus size is
# not load-bearing. retired-skills.txt names a skill absent from this
# corpus, so every run also exercises the retired sweep as a no-op.
CMD_SKILL = "skills/spec-review"
INTENT_SKILL = "skills/spec-define"
SHAPE_SKILL = "skills/spec-design"
EXECUTE_SKILL = "skills/spec-build"
# The exact flat-command set a fresh install must land in every command
# root: one command per skill (spec-build D-033), each a skill-named
# router (spec-design D-048). The bijection is pinned by
# test_commands_map_one_to_one_to_skills.
ALL_COMMANDS = (
    "spec-discover", "spec-review", "spec-build",
    "spec-define", "spec-design", "spec-ship", "spec-release",
    "spec-factory",
)
SYNC_CORPUS = (
    "tools/sync.sh",
    "tools/ownership.py",
    "tools/omp-defs.py",
    "tools/agent-defs.py",
    "tools/brief_grammar.py",
    "tools/hooks.py",
    "tools/kit-rules.py",
    "tools/parity.py",
    "tools/retired-skills.txt",
    "rules/engineering-rules.md",
    "rules/agent-limits.md",
    "skills/spec-discover/SKILL.md",
    "skills/spec-discover/VERSION",
    "skills/spec-discover/commands/spec-discover.md",
    f"{CMD_SKILL}/SKILL.md",
    f"{CMD_SKILL}/VERSION",
    f"{CMD_SKILL}/commands/spec-review.md",
    f"{CMD_SKILL}/.claude-plugin/plugin.json",
    f"{CMD_SKILL}/tests/run.sh",
    f"{CMD_SKILL}/scripts/gate.sh",
    f"{CMD_SKILL}/scripts/review_orchestrator.py",
    f"{CMD_SKILL}/agents/spec-review-fixer.md",
    f"{INTENT_SKILL}/SKILL.md",
    f"{INTENT_SKILL}/VERSION",
    f"{INTENT_SKILL}/commands/spec-define.md",
    f"{INTENT_SKILL}/protocol/shared-protocol.md",
    f"{INTENT_SKILL}/agents/analyst.md",
    f"{SHAPE_SKILL}/SKILL.md",
    f"{SHAPE_SKILL}/VERSION",
    f"{SHAPE_SKILL}/commands/spec-design.md",
    f"{SHAPE_SKILL}/protocol/shared-protocol.md",
    f"{SHAPE_SKILL}/agents/architect.md",
    f"{SHAPE_SKILL}/agents/auditor.md",
    f"{EXECUTE_SKILL}/SKILL.md",
    f"{EXECUTE_SKILL}/VERSION",
    f"{EXECUTE_SKILL}/commands/spec-build.md",
    f"{EXECUTE_SKILL}/commands/extra.txt",
    f"{EXECUTE_SKILL}/protocol/shared-protocol.md",
    f"{EXECUTE_SKILL}/agents/developer.md",
    f"{EXECUTE_SKILL}/agents/auditor.md",
    "agents/developer.md",
    "agents/auditor.md",
    "agents/tester.md",
    "agents/spec-review-fixer.md",
    "skills/spec-ship/SKILL.md",
    "skills/spec-ship/VERSION",
    "skills/spec-ship/commands/spec-ship.md",
    "skills/spec-ship/agents/integrator.md",
    "agents/integrator.md",
    "skills/spec-release/SKILL.md",
    "skills/spec-release/VERSION",
    "skills/spec-release/commands/spec-release.md",
    "skills/spec-release/agents/release-manager.md",
    "agents/release-manager.md",
    "skills/spec-factory/SKILL.md",
    "skills/spec-factory/VERSION",
    "skills/spec-factory/commands/spec-factory.md",
    "skills/spec-factory/agents/factory-builder.md",
    "agents/factory-builder.md",
    "skills/spec-design/scripts/check.py",
    "skills/spec-design/scripts/contract.py",
    "skills/spec-design/scripts/freeze.py",
    "skills/spec-design/scripts/graph.py",
    "skills/spec-design/scripts/specstate.py",
    "skills/spec-design/scripts/telemetry.py",
)

# a brief's grammar lines, as top-level frontmatter (an indented
# continuation of a folded description never matches)
GRAMMAR_LINE = re.compile(r"^(?:model|model-step|effort):.*\n", re.M)


def with_grammar_lines(text: str, *lines: str) -> str:
    """A brief's text with its grammar lines replaced by `lines`, last
    in the frontmatter."""
    front, _, body = text.partition("\n---\n")
    return (GRAMMAR_LINE.sub("", front) + "\n"
            + "".join(f"{line}\n" for line in lines) + "---\n" + body)


class SyncShBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="syncsh-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "repo"
        for rel in SYNC_CORPUS:
            dest = self.repo / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            # copy2 keeps modes — the X_OK assertions ride on them
            shutil.copy2(REPO_ROOT / rel, dest)
        self.home = self.tmp / "home"
        self.home.mkdir()

    def run_sync(self, *argv):
        return subprocess.run(
            ["bash", str(self.repo / "tools" / "sync.sh"), *argv],
            env=dict(os.environ, HOME=str(self.home)),
            capture_output=True, text=True, timeout=300)

    def skill_root(self, *parts):
        return self.home.joinpath(
            ".claude", "skills", "spec-review", *parts)

    def home_snapshot(self):
        """relpath -> sha256 for every file under the temp HOME."""
        return {
            str(p.relative_to(self.home)):
                hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(self.home.rglob("*")) if p.is_file()
        }

    def plan_kinds(self, out):
        """Decision kinds from a --dry-run's `plan  <kind> <path>` lines."""
        return [line.split()[1] for line in out.splitlines()
                if line.startswith("plan  ")]


class SyncShTests(SyncShBase):
    def test_fresh_install_is_clean_and_idempotent(self):
        r1 = self.run_sync()
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        self.assertTrue((self.skill_root("SKILL.md")).is_file())
        # a skill's own-name router landed in a command root
        self.assertTrue(
            (self.home / ".agents" / "commands"
             / "spec-review.md").is_file())
        # the skill trees and their routers install through the same loop
        self.assertTrue(
            (self.home / ".claude" / "skills" / "spec-define"
             / "SKILL.md").is_file())
        self.assertTrue(
            (self.home / ".claude" / "skills" / "spec-design"
             / "SKILL.md").is_file())
        self.assertTrue(
            (self.home / ".claude" / "skills" / "spec-build"
             / "SKILL.md").is_file())
        self.assertTrue(
            (self.home / ".agents" / "commands" / "spec-define.md").is_file())
        # skills-tree provenance ledger exists and is excluded from verify
        self.assertTrue(self.skill_root(LEDGER).is_file())
        # atomic replacement preserves the shipped executable bits
        self.assertTrue(
            os.access(self.skill_root("scripts", "gate.sh"), os.X_OK))
        r2 = self.run_sync()
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        # no installer scratch survives a completed apply
        self.assertEqual(list(self.home.rglob(f"{LEDGER}.tmp*")), [])

    def test_claude_skill_copy_is_a_plain_skill_not_a_plugin(self):
        # a manifest makes Claude Code list the copy's agents and
        # commands a second time beside the flat roots
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        claude = self.skill_root()
        compat = self.home / ".agents" / "skills" / "spec-review"
        self.assertTrue((claude / "agents" / "spec-review-fixer.md").is_file())
        self.assertTrue(self.home.joinpath(
            ".claude", "skills", "spec-design", "protocol",
            "shared-protocol.md").is_file())
        for gone in (".claude-plugin", "commands", "tests"):
            self.assertFalse((claude / gone).exists(), gone)
        self.assertTrue((compat / ".claude-plugin" / "plugin.json").is_file())
        self.assertTrue((compat / "commands" / "spec-review.md").is_file())
        self.assertFalse((compat / "tests").exists())
        # an older deploy's ledgered manifest is swept, its dir with it
        legacy = claude / ".claude-plugin" / "plugin.json"
        legacy.parent.mkdir()
        shutil.copy2(self.repo / CMD_SKILL / ".claude-plugin" / "plugin.json",
                     legacy)
        with open(claude / LEDGER, "a") as ledger:
            ledger.write(hashlib.sha256(legacy.read_bytes()).hexdigest()
                         + " .claude-plugin/plugin.json\n")
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((claude / ".claude-plugin").exists())

    def test_fresh_install_lands_exactly_the_command_set(self):
        # eight commands, nothing more, nothing less.
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        for root in (".agents", ".claude", ".zcode"):
            installed = {p.name for p in
                         (self.home / root / "commands").glob("*.md")}
            self.assertEqual(
                installed, {f"{base}.md" for base in ALL_COMMANDS},
                f"~/{root}/commands vs the shipped command set")

    def test_commands_map_one_to_one_to_skills(self):
        """One /spec-* command per skill (spec-build D-033): the
        shipped routers' `skills:` frontmatter names every shipping
        skill exactly once — a bijection — and every command root
        installs exactly that set."""
        shipped = sorted((self.repo / "skills").glob("*/commands/*.md"))
        self.assertEqual(len(shipped), 8, [str(p) for p in shipped])
        owners = []
        for p in shipped:
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.startswith("skills:"):
                    owners.append(line.split(":", 1)[1].strip())
                    break
            else:
                self.fail(f"{p} carries no `skills:` frontmatter")
        skills = sorted(
            q.name for q in (self.repo / "skills").iterdir()
            if (q / "SKILL.md").is_file())
        self.assertEqual(len(skills), 8, skills)
        self.assertEqual(sorted(owners), skills,
                         "command→skill ownership is not one-to-one")
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        for root in (".agents", ".claude", ".zcode"):
            installed = sorted(
                p.stem for p in (self.home / root / "commands")
                .glob("spec-*.md"))
            self.assertEqual(installed, sorted(ALL_COMMANDS), root)

    def test_installer_scratch_leftover_is_not_a_foreign_file(self):
        # Atomic replacement stages through LEDGER_NAME-prefixed
        # scratch in the destination's own directory; a leftover from a
        # killed run sits in the namespace every classifier excludes, so
        # it can never wedge the next sync as a "foreign file".
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        scratch = self.skill_root(f"{LEDGER}.tmp-SKILL.md.tmp")
        scratch.write_text("partial bytes from a killed run\n")
        deep = self.skill_root("scripts", f"{LEDGER}.tmp-graph.py.tmp")
        deep.write_text("partial bytes\n")
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("REFUSE", r.stdout)
        self.assertIn("partial bytes", scratch.read_text())  # inert, not adopted

    def test_command_update_replaces_content_and_ledger_atomically(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        root = self.home / ".agents" / "commands"
        dest = root / "spec-review.md"
        master = (self.repo / CMD_SKILL
                  / "commands" / "spec-review.md")
        master.write_text(
            master.read_text() + "\n<!-- touched by master -->\n")
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("touched by master", dest.read_text())
        entries = [line for line in (root / LEDGER).read_text().splitlines()
                   if line.endswith(" spec-review")]
        self.assertEqual(
            entries,
            [f"{hashlib.sha256(dest.read_bytes()).hexdigest()}"
             " spec-review"])

    def test_foreign_file_in_skills_tree_is_refused_and_kept(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        foreign = self.skill_root("scripts", "zzz-foreign.py")
        foreign.write_text("# not ours\n")
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSE", r.stdout)
        self.assertTrue(foreign.is_file())  # never clobbered

    def test_same_path_owned_update_is_applied(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        master = (self.repo / CMD_SKILL
                  / "scripts" / "gate.sh")
        master.write_text(master.read_text() + "# touched by master\n")
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        dest = (self.home / ".agents" / "skills" / "spec-review"
                / "scripts" / "gate.sh")
        self.assertIn("# touched by master", dest.read_text())

    def test_foreign_file_blocks_stale_removal_in_same_tree(self):
        # a foreign file anywhere in the tree defers every removal too
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        (self.repo / CMD_SKILL / "scripts" / "gate.sh").unlink()
        skill_tree = (self.home / ".agents" / "skills" / "spec-review")
        foreign = skill_tree / "scripts" / "review_orchestrator.py"
        foreign.write_text(foreign.read_text() + "# hand-edited\n")
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSE", r.stdout)
        # stale-own gate.sh survives: nothing is removed from a tree
        # that holds a foreign file
        self.assertTrue((skill_tree / "scripts" / "gate.sh").is_file())
        self.assertIn("hand-edited", foreign.read_text())

    def test_stale_own_file_is_cleaned_via_ledger(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        dest = (self.home / ".agents" / "skills" / "spec-review"
                / "scripts" / "gate.sh")
        self.assertTrue(dest.is_file())
        # master (the repo copy) drops the file: ledger proves we shipped
        # it, so the next sync removes it instead of refusing
        (self.repo / CMD_SKILL / "scripts" / "gate.sh").unlink()
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("clean", r.stdout)
        self.assertFalse(dest.exists())

    def test_foreign_def_in_claude_agents_root_is_refused(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        dest = self.home / ".claude" / "agents" / "spec-review-fixer.md"
        dest.write_text("---\nname: spec-review-fixer\n---\nhand-edited\n")
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSE", r.stdout)
        self.assertIn("hand-edited", dest.read_text())

    def test_absent_harness_homes_are_skipped_not_created(self):
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("skip", r.stdout)
        self.assertFalse((self.home / ".config" / "opencode").exists())
        self.assertFalse((self.home / ".factory").exists())

    def test_version_drift_fails_the_sync(self):
        (self.repo / CMD_SKILL / "VERSION").write_text("9.9.9\n")
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("DRIFT", r.stdout)

    def test_oversized_description_fails_the_sync(self):
        # zcode/claude loaders reject descriptions over 1024 chars — the
        # skill silently fails to register; sync must catch it first
        sk = self.repo / CMD_SKILL / "SKILL.md"
        sk.write_text(sk.read_text().replace(
            "\nmetadata:", "\n  " + "x" * 1100 + "\nmetadata:", 1))
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("1024", r.stdout)

    def developer_brief(self, *lines) -> Path:
        """The corpus's developer brief, its grammar lines replaced."""
        brief = self.repo / EXECUTE_SKILL / "agents" / "developer.md"
        brief.write_text(with_grammar_lines(brief.read_text(), *lines))
        return brief

    def test_an_off_grammar_brief_stops_the_sync_before_any_write(self):
        # omp-defs.py's preflight render is the whole sync's grammar gate:
        # a token outside the allow-list refuses every install, the
        # byte-copy ones (Claude, agy) included — they have no generator
        # of their own to refuse
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        before = self.home_snapshot()
        brief = self.developer_brief("model: glm-4.6")
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("PREFLIGHT FAILED — nothing was written", r.stdout)
        self.assertIn(f"{brief}: `model: glm-4.6` — model takes `inherit` "
                      "or `sonnet`", r.stdout + r.stderr)
        self.assertEqual(self.home_snapshot(), before)

    def test_the_marker_and_effort_reach_omp_and_the_byte_copies(self):
        # the brief is the artifact Claude Code reads, grammar lines
        # included; omp's def renders them into omp's own vocabulary
        brief = self.developer_brief("model: inherit", "model-step: step-up",
                                     "effort: high")
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        claude = self.home / ".claude" / "agents" / "developer.md"
        self.assertEqual(claude.read_bytes(), brief.read_bytes())
        omp = (self.home / ".omp" / "agent" / "agents"
               / "developer.md").read_text()
        self.assertIn('model: "@slow"\n', omp)
        self.assertIn("thinking-level: high\n", omp)
        self.assertNotIn("model-step", omp)
        self.assertNotIn("effort", omp)
        # the rendered def is what a later --check expects of it
        r2 = self.run_sync("--check")
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)

    def test_optional_dialects_carry_neither_grammar_line(self):
        # a droid def is always `model: inherit`; opencode and Kilo defs
        # carry no model line at all; none of the three forwards
        # `model-step` or `effort` (Kilo would pass them to the provider)
        for home in (".config/opencode", ".factory", ".config/kilo"):
            (self.home / home).mkdir(parents=True)
        self.developer_brief("model: inherit", "model-step: step-up",
                             "effort: high")
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        roots = {"droid": self.home / ".factory" / "droids",
                 "opencode": self.home / ".config" / "opencode" / "agents",
                 "kilo": self.home / ".config" / "kilo" / "agent"}
        for target, root in roots.items():
            with self.subTest(target=target):
                text = (root / "developer.md").read_text()
                self.assertIn("Execution-mode agent", text)  # body verbatim
                fm = text.partition("\n---\n")[0]
                self.assertNotIn("model-step", fm)
                self.assertNotIn("effort", fm.lower())
                if target == "droid":
                    self.assertIn("\nmodel: inherit\n", fm)
                else:
                    self.assertNotIn("model:", fm)
                # the omission is said, once per dialect per brief
                notices = {line for line in r.stdout.splitlines()
                           if line.startswith(
                               f"notice {target} def developer.md: ")}
                self.assertEqual(len(notices), 1, notices)
        self.assertEqual(self.run_sync("--check").returncode, 0)

    def test_late_skills_root_collision_writes_nothing_anywhere(self):
        # A pending master update plus a hand-edit collision in the LAST
        # skills root must not half-update the earlier roots: the
        # preflight plans all roots first, so the whole HOME — content
        # and ledgers — stays byte-identical and the run exits nonzero.
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        master = (self.repo / CMD_SKILL / "scripts" / "gate.sh")
        master.write_text(master.read_text() + "# touched by master\n")
        late = (self.home / ".omp" / "agent" / "skills" / "spec-review"
                / "scripts" / "gate.sh")
        late.write_text(late.read_text() + "# hand-edited\n")
        before = self.home_snapshot()
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSE", r.stdout)
        self.assertIn("PREFLIGHT FAILED", r.stdout)
        self.assertIn("hand-edited", late.read_text())
        first = (self.home / ".agents" / "skills" / "spec-review"
                 / "scripts" / "gate.sh")
        self.assertNotIn("touched by master", first.read_text())
        self.assertEqual(self.home_snapshot(), before)

    def test_late_omp_def_collision_writes_nothing_anywhere(self):
        # Same zero-write contract through the omp defs root, whose
        # per-skill manifest is that plan's ledger: a hand-edited def
        # there refuses before any other destination is touched.
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        master = (self.repo / CMD_SKILL / "scripts" / "gate.sh")
        master.write_text(master.read_text() + "# touched by master\n")
        late = (self.home / ".omp" / "agent" / "agents"
                / "spec-review-fixer.md")
        late.write_text(late.read_text() + "\nhand-edited\n")
        before = self.home_snapshot()
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSE", r.stdout)
        self.assertIn("PREFLIGHT FAILED", r.stdout)
        self.assertIn("hand-edited", late.read_text())
        self.assertEqual(self.home_snapshot(), before)

    def test_late_collision_on_fresh_install_creates_nothing(self):
        # A foreign file in the last-planned command root (droid, gated
        # on ~/.factory existing) must cost zero writes on a fresh
        # install: not even the first skill root gets created.
        (self.home / ".factory" / "commands").mkdir(parents=True)
        foreign = (self.home / ".factory" / "commands"
                   / "spec-review.md")
        foreign.write_text("# a hand-written note, not the wrapper\n")
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSE", r.stdout)
        self.assertIn("PREFLIGHT FAILED", r.stdout)
        self.assertIn("hand-written note", foreign.read_text())
        for root in (".agents", ".claude", ".zcode", ".omp"):
            self.assertFalse((self.home / root).exists(), root)

    def test_foreign_optional_agent_defs_write_nothing_anywhere(self):
        # The optional agent-def roots (droid, opencode) are planned like
        # every other destination: a foreign file there must fail the
        # preflight before the first write — not mid-apply with the
        # skill roots already updated.
        for foreign_rel in (
                ".factory/droids/spec-review-fixer.md",
                ".config/opencode/agents/spec-review-fixer.md"):
            foreign = self.home / foreign_rel
            foreign.parent.mkdir(parents=True, exist_ok=True)
            foreign.write_text(
                "---\nname: spec-review-fixer\nstale: old deploy\n")
            before = self.home_snapshot()
            r = self.run_sync()
            self.assertNotEqual(r.returncode, 0, foreign_rel)
            self.assertIn("REFUSE", r.stdout, foreign_rel)
            self.assertIn("PREFLIGHT FAILED", r.stdout, foreign_rel)
            self.assertIn("stale: old deploy", foreign.read_text())
            self.assertEqual(self.home_snapshot(), before, foreign_rel)
            foreign.unlink()

    def test_dry_run_reports_the_plan_and_writes_nothing(self):
        # --dry-run prints the planner's create/update/unchanged/
        # delete/refuse decisions and touches no destination — a fresh
        # HOME stays completely empty.
        r = self.run_sync("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        kinds = self.plan_kinds(r.stdout)
        self.assertIn("create", kinds)
        self.assertNotIn("refuse", kinds)
        self.assertEqual(list(self.home.rglob("*")), [])
        # once installed, the same plan reports unchanged and nothing
        # else — plan-level idempotence, still zero writes
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        before = self.home_snapshot()
        r2 = self.run_sync("--dry-run")
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(set(self.plan_kinds(r2.stdout)), {"unchanged"})
        self.assertEqual(self.home_snapshot(), before)

    def test_dry_run_reports_update_delete_refuse_and_writes_nothing(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        master = (self.repo / CMD_SKILL / "scripts" / "gate.sh")
        master.write_text(master.read_text() + "# touched by master\n")
        (self.repo / CMD_SKILL / "scripts"
         / "review_orchestrator.py").unlink()
        foreign = self.skill_root("scripts", "zzz-foreign.py")
        foreign.write_text("# not ours\n")
        before = self.home_snapshot()
        r = self.run_sync("--dry-run")
        self.assertNotEqual(r.returncode, 0)
        kinds = self.plan_kinds(r.stdout)
        self.assertIn("update", kinds)
        self.assertIn("delete", kinds)
        self.assertIn("REFUSE", r.stdout)
        self.assertIn("PREFLIGHT FAILED", r.stdout)
        # nothing the plan describes was applied
        self.assertNotIn("touched by master",
                         self.skill_root("scripts", "gate.sh").read_text())
        self.assertTrue(
            self.skill_root("scripts", "review_orchestrator.py").is_file())
        self.assertTrue(foreign.is_file())
        self.assertEqual(self.home_snapshot(), before)

    def test_check_reports_drift_and_writes_nothing(self):
        # nothing installed yet: every destination is MISSING, and the
        # check creates none of them
        r = self.run_sync("--check")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("MISSING", r.stdout)
        self.assertEqual(list(self.home.rglob("*")), [])
        # installed and current: clean, twice, zero writes
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        before = self.home_snapshot()
        for _ in range(2):
            ok = self.run_sync("--check")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("OK", ok.stdout)
            self.assertEqual(self.home_snapshot(), before)
        # a master that moved on is DRIFT — reported, never applied
        master = (self.repo / CMD_SKILL / "scripts" / "gate.sh")
        master.write_text(master.read_text() + "# touched by master\n")
        r2 = self.run_sync("--check")
        self.assertNotEqual(r2.returncode, 0)
        self.assertIn("DRIFT", r2.stdout)
        self.assertNotIn("touched by master",
                         self.skill_root("scripts", "gate.sh").read_text())
        self.assertEqual(self.home_snapshot(), before)
        # a hand-edited owned file is refused by the preflight and kept
        dest = self.skill_root("scripts", "gate.sh")
        edited = dest.read_text() + "# hand-edited\n"
        dest.write_text(edited)
        after_edit = self.home_snapshot()
        r3 = self.run_sync("--check")
        self.assertNotEqual(r3.returncode, 0)
        self.assertIn("REFUSE", r3.stdout)
        self.assertEqual(dest.read_text(), edited)
        self.assertEqual(self.home_snapshot(), after_edit)

    def test_divergent_twin_brief_refuses_in_preflight_and_writes_nothing(self):
        # spec-build ships byte-identical twins of spec-review's three lens
        # briefs and panel-protocol.md (spec-build D-079). Alphabetical SKILLS
        # order makes spec-build the first owner in flat def roots; identical
        # twins install cleanly (spec-review skips), while a divergent twin
        # trips def_dedup_gate in preflight and writes nothing anywhere.
        twins = (
            "agents/spec-review-correctness.md",
            "agents/spec-review-security.md",
            "agents/spec-review-quality.md",
            "protocol/panel-protocol.md",
        )
        for rel in twins:
            for skill in (EXECUTE_SKILL, CMD_SKILL):
                dest = self.repo / skill / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO_ROOT / skill / rel, dest)
            if rel.startswith("agents/"):
                shutil.copy2(REPO_ROOT / rel, self.repo / rel)

        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        self.assertIn(
            "shared archetype, byte-identical (owned by an earlier skill)",
            r0.stdout)
        chk0 = self.run_sync("--check")
        self.assertEqual(chk0.returncode, 0, chk0.stdout + chk0.stderr)

        before = self.home_snapshot()
        victim = self.repo / CMD_SKILL / "agents" / "spec-review-correctness.md"
        victim.write_text(victim.read_text() + "\n<!-- diverged -->\n")
        for argv in ((), ("--check",)):
            r = self.run_sync(*argv)
            self.assertNotEqual(r.returncode, 0, argv)
            self.assertIn("REFUSE archetype spec-review-correctness.md",
                          r.stderr)
            self.assertIn("spec-review's brief differs from spec-build's",
                          r.stderr)
            self.assertIn("PREFLIGHT FAILED — nothing was written", r.stdout)
            self.assertEqual(self.home_snapshot(), before, argv)

    def test_mode_flags_are_validated_before_anything_runs(self):
        self.assertEqual(self.run_sync("--bogus").returncode, 2)
        self.assertEqual(
            self.run_sync("--dry-run", "--check").returncode, 2)
        self.assertEqual(list(self.home.rglob("*")), [])


class DroidCommandsTests(SyncShBase):
    """Factory Droid's own command root (~/.factory/commands) — gated on
    the harness home existing (never fabricated), same provenance-ledger
    discipline as the other command roots, kept as a separate sync.sh
    block."""

    def test_commands_install_when_factory_home_exists(self):
        (self.home / ".factory").mkdir()
        r1 = self.run_sync()
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        for base in ALL_COMMANDS:
            self.assertTrue(
                (self.home / ".factory" / "commands" / f"{base}.md").is_file(),
                base)
        self.assertTrue(
            (self.home / ".factory" / "commands" / LEDGER).is_file())
        r2 = self.run_sync()
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)

class KiloCommandsTests(SyncShBase):
    """Kilo CLI's command + agent roots (~/.config/kilo/command,
    ~/.config/kilo/agent) — gated on the harness's global config dir
    existing (never fabricated), same provenance-ledger discipline as
    every other root."""

    def test_absent_kilo_home_skips_loudly(self):
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("skip  kilo commands", r.stdout)
        self.assertIn("skip  kilo defs", r.stdout)
        self.assertIn("skip  kilo skills", r.stdout)
        self.assertFalse((self.home / ".config" / "kilo").exists())

    def test_commands_defs_and_skills_install_when_kilo_home_exists(self):
        (self.home / ".config" / "kilo").mkdir(parents=True)
        r1 = self.run_sync()
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        # the full redistributed command set lands in Kilo's command root
        for base in ALL_COMMANDS:
            self.assertTrue(
                (self.home / ".config" / "kilo" / "command"
                 / f"{base}.md").is_file(), base)
        self.assertTrue(
            (self.home / ".config" / "kilo" / "command" / LEDGER).is_file())
        # and the skill trees land in Kilo's native skills root
        for skill in ("spec-discover", "spec-review",
                      "spec-define", "spec-design", "spec-build",
                      "spec-ship", "spec-release", "spec-factory"):
            self.assertTrue(
                (self.home / ".config" / "kilo" / "skills" / skill
                 / "SKILL.md").is_file(), skill)
        # agent dialect: subagent mode + derived permission map
        fixer = (self.home / ".config" / "kilo" / "agent"
                 / "spec-review-fixer.md").read_text()
        self.assertIn("mode: subagent", fixer)
        self.assertIn("  task: deny", fixer)
        self.assertIn("  edit: allow", fixer)
        r2 = self.run_sync()
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)

class StaleCommandPruneTests(SyncShBase):
    """A name that leaves extra.txt must not linger in flat command
    roots, and a renamed brief's old def must not linger in an agent
    root; a foreign file at an unclaimed name is shared turf and stays
    untouched."""

    @staticmethod
    def ledger_names(root):
        """The names a flat root's provenance ledger lists."""
        ledger = root / LEDGER
        return ({line.split(" ", 1)[1]
                 for line in ledger.read_text().splitlines()}
                if ledger.is_file() else set())

    def test_renamed_extra_name_is_pruned_and_foreign_survives(self):
        commands = self.repo / CMD_SKILL / "commands"
        (commands / "legacy.md").write_text("# legacy wrapper\n",
                                            encoding="utf-8")
        extra = commands / "extra.txt"
        extra.write_text("legacy\n", encoding="utf-8")
        r1 = self.run_sync()
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        legacy = self.home / ".claude" / "commands" / "legacy.md"
        self.assertTrue(legacy.is_file())

        extra.unlink()
        (commands / "legacy.md").unlink()
        foreign = self.home / ".claude" / "commands" / "plan.md"
        foreign.write_text("# someone else's plan\n", encoding="utf-8")
        r2 = self.run_sync()
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertFalse(legacy.exists())
        self.assertTrue(foreign.is_file())

    def test_renamed_brief_def_is_pruned_and_foreign_survives(self):
        agents = self.repo / INTENT_SKILL / "agents"
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        old = self.home / ".claude" / "agents" / "analyst.md"
        self.assertTrue(old.is_file())

        (agents / "analyst.md").rename(agents / "investigator.md")
        foreign = self.home / ".claude" / "agents" / "someone-else.md"
        foreign.write_text("---\nname: someone-else\n---\n", encoding="utf-8")
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(old.exists())
        self.assertTrue((old.parent / "investigator.md").is_file())
        self.assertTrue(foreign.is_file())

    def test_namespaced_review_def_is_pruned_and_a_foreign_one_survives(
            self):
        # spec-review D-026 renamed `review-<role>` to
        # `spec-review-<role>`: the retired name is a suffix of the
        # shipped one, so the prune must match whole names, and every
        # agent root retires the def a prior sync deployed under the
        # old name.
        agents = self.repo / CMD_SKILL / "agents"
        retired = agents / "review-correctness.md"
        renamed = agents / "spec-review-correctness.md"
        pre_rename = ("---\nname: review-correctness\n"
                      "description: the correctness lens, as last released\n"
                      "tools: Read, Grep, Glob, Bash\n---\n"
                      "# Correctness reviewer\n")
        retired.write_text(pre_rename, encoding="utf-8")
        (self.home / ".config" / "opencode").mkdir(parents=True)
        claude = self.home / ".claude" / "agents"
        opencode = self.home / ".config" / "opencode" / "agents"
        omp = self.home / ".omp" / "agent" / "agents"

        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        for root in (claude, opencode, omp):
            self.assertTrue((root / retired.name).is_file(), root)
        for root in (claude, opencode):
            self.assertIn(retired.name, self.ledger_names(root), root)
        self.assertIn(
            f"{hashlib.sha256(pre_rename.encode('utf-8')).hexdigest()}"
            f" {retired.name}",
            (claude / LEDGER).read_text().splitlines(),
            "the ledger does not hold the pre-rename hash")

        # the rename: the file stem and the frontmatter name move
        renamed.write_text(pre_rename.replace(
            "name: review-correctness", "name: spec-review-correctness", 1),
            encoding="utf-8")
        retired.unlink()
        chk = self.run_sync("--check")
        self.assertNotEqual(chk.returncode, 0)
        self.assertIn(f"STALE {claude / retired.name}", chk.stdout)
        # --check names the stale def and removes nothing
        self.assertTrue((claude / retired.name).is_file())

        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"clean {claude / retired.name} (stale deploy)",
                      r.stdout)
        for root in (claude, opencode, omp):
            self.assertFalse((root / retired.name).exists(), root)
            self.assertTrue((root / renamed.name).is_file(), root)
        self.assertEqual((claude / renamed.name).read_bytes(),
                         renamed.read_bytes())
        for root in (claude, opencode):
            names = self.ledger_names(root)
            self.assertIn(renamed.name, names, root)
            self.assertNotIn(retired.name, names, root)

        # another plugin's agent at the retired name, in a root whose
        # ledger no longer lists it: nothing proves it ours, so the kit
        # neither prunes it nor refuses it
        foreign = claude / retired.name
        foreign_text = ("---\nname: review-correctness\n---\n"
                        "another plugin's agent\n")
        foreign.write_text(foreign_text, encoding="utf-8")
        r2 = self.run_sync()
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertNotIn("REFUSE", r2.stdout)
        self.assertNotIn(f"STALE {foreign}", r2.stdout)
        self.assertEqual(foreign.read_text(encoding="utf-8"), foreign_text)


class KitRulesSyncTests(SyncShBase):
    """tools/kit-rules.py wiring: sync refreshes the four
    § Engineering rules carrier sections from the canonical
    rules/engineering-rules.md before installing, and --check reports a
    hand-edited carrier as DRIFT without writing anything."""

    @staticmethod
    def hand_edit(carrier):
        heading = "## Engineering rules (kit-wide)\n"
        carrier.write_text(carrier.read_text().replace(
            heading, heading + "stale hand-edit\n", 1))

    def test_sync_refreshes_a_stale_carrier_and_installs_fresh(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        carrier = (self.repo / "skills" / "spec-review" / "agents"
                   / "spec-review-fixer.md")
        self.hand_edit(carrier)
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # the committed carrier was regenerated back to the source
        self.assertNotIn("stale hand-edit", carrier.read_text())
        # and the installed copies carry the fresh section too
        installed = (self.home / ".agents" / "skills" / "spec-review"
                     / "agents" / "spec-review-fixer.md").read_text()
        self.assertNotIn("stale hand-edit", installed)

    def test_check_reports_stale_carrier_as_drift_and_writes_nothing(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        carrier = (self.repo / "skills" / "spec-review" / "agents"
                   / "spec-review-fixer.md")
        self.hand_edit(carrier)
        before = self.home_snapshot()
        r = self.run_sync("--check")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("DRIFT", r.stdout)
        self.assertIn("stale hand-edit", carrier.read_text())
        self.assertEqual(self.home_snapshot(), before)



class RetiredSkillSweepTests(SyncShBase):
    """tools/retired-skills.txt + sync's retired sweep:
    a listed skill whose master is gone is swept from the install roots,
    deletion authority being the provenance ledgers alone — a foreign
    file in the retired tree is refused, never deleted; while the master
    still ships the sweep is a guarded no-op."""

    def test_master_still_shipping_is_a_guarded_no_op(self):
        # the committed list names spec-to-prod, which the repo no longer
        # ships, so the guarded no-op is staged by planting a minimal
        # master in the fixture repo — the sweep must skip the name and
        # leave a staged installed tree completely untouched
        monolith = self.repo / "skills" / "spec-to-prod"
        monolith.mkdir(parents=True)
        (monolith / "SKILL.md").write_text("# monolith deploy\n")
        tree = self.home / ".claude" / "skills" / "spec-to-prod"
        tree.mkdir(parents=True)
        (tree / "SKILL.md").write_text("# monolith deploy\n")
        (tree / LEDGER).write_text(
            hashlib.sha256(b"# monolith deploy\n").hexdigest()
            + " SKILL.md\n")
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(
            "skip retired sweep for spec-to-prod — master still ships;"
            " activate at its retirement", r.stdout)
        self.assertEqual((tree / "SKILL.md").read_text(), "# monolith deploy\n")

    def test_sweep_removes_proven_files_and_refuses_foreign(self):
        # skills/retired-skill is absent from the fixture repo; its
        # installed tree at a root holds two ledger-proven deploys plus
        # one planted foreign file
        (self.repo / "tools" / "retired-skills.txt").write_text(
            "retired-skill\n", encoding="utf-8")
        tree = self.home / ".claude" / "skills" / "retired-skill"
        deploy = {
            "SKILL.md": "# old deploy\n",
            "scripts/engine.py": "print('old')\n",
        }
        lines = []
        for rel, text in deploy.items():
            p = tree / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
            lines.append(f"{hashlib.sha256(text.encode()).hexdigest()} {rel}")
        (tree / LEDGER).write_text("\n".join(lines) + "\n")
        foreign = tree / "notes.md"
        foreign.write_text("# someone else's file\n")
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSE", r.stdout)
        # exactly the provenance-backed files went, nothing else
        for rel in deploy:
            self.assertFalse((tree / rel).exists(), rel)
        self.assertEqual(foreign.read_text(), "# someone else's file\n")
        self.assertTrue(
            (self.home / ".claude" / "skills" / "spec-review"
             / "SKILL.md").is_file())


class GuardSyncTests(SyncShBase):
    """The approval guard installs like the skills and commands beside
    it — unconditionally, on the first sync, for both primary harness
    roots: one generated script and its registration text per root,
    planned with every other destination, landed through the
    provenance ledger, byte-checked by --check, swept like the agent
    defs, and never registered: the settings file stays the owner's to
    edit."""

    HOMES = {"claude": ".claude", "zcode": ".zcode"}
    SETTINGS = {"claude": ".claude/settings.json",
                "zcode": ".zcode/cli/config.json"}
    FREEZE = {"claude": ".claude/skills/spec-design/scripts/freeze.py",
              "zcode": ".agents/skills/spec-design/scripts/freeze.py"}
    GUARD_FILES = ("spec-kit-guard.py", "REGISTER.md")

    def guard_root(self, target):
        return self.home / self.HOMES[target] / "spec-dev-kit"

    def recommended(self, target):
        return (f"recommended: register the approval guard — paste "
                f"{self.guard_root(target) / 'REGISTER.md'} into "
                f"{self.home / self.SETTINGS[target]}")

    def test_a_fresh_home_gets_both_guards_on_its_first_sync(self):
        self.assertEqual(list(self.home.rglob("*")), [])
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for target in self.HOMES:
            root = self.guard_root(target)
            entries = dict((name, sha) for sha, name in
                           (line.split(" ", 1) for line
                            in (root / LEDGER).read_text().splitlines()))
            self.assertEqual(sorted(entries), sorted(self.GUARD_FILES), target)
            for name, sha in entries.items():
                self.assertEqual(
                    sha, hashlib.sha256((root / name).read_bytes()).hexdigest())
            freeze = self.home / self.FREEZE[target]
            self.assertTrue(freeze.is_file())
            self.assertIn(f'FREEZE_PY = "{freeze}"',
                          (root / "spec-kit-guard.py").read_text())
            guard = str(root / "spec-kit-guard.py")
            pasted = (f'python3 \\"{guard}\\"' if target == "claude"
                      else f'"args": ["{guard}"]')
            self.assertIn(pasted, (root / "REGISTER.md").read_text())
            # installed, not registered
            self.assertFalse((self.home / self.SETTINGS[target]).exists())
        self.assertEqual(r.stdout.splitlines()[-2:],
                         [self.recommended("claude"), self.recommended("zcode")])
        ok = self.run_sync("--check")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

    def test_a_hand_edited_guard_is_refused_by_check_and_by_a_rerun(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        root = self.guard_root("claude")
        (root / "spec-kit-guard.py").write_text("# hand-edited\n")
        before = self.home_snapshot()
        for argv in (("--check",), ()):
            r = self.run_sync(*argv)
            self.assertNotEqual(r.returncode, 0, argv)
            self.assertIn(f"REFUSE {root / 'spec-kit-guard.py'} — foreign file",
                          r.stdout)
            self.assertIn("PREFLIGHT FAILED", r.stdout)
            self.assertEqual(self.home_snapshot(), before, argv)

    def test_check_reports_a_guard_the_kit_moved_past_and_a_sync_updates_it(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        # a later kit renders the guard differently; the installed file
        # is still the ledgered deploy of the earlier one
        generator = self.repo / "tools" / "hooks.py"
        generator.write_text(generator.read_text().replace(
            "REASONS = {", "REASONS = {  # a later kit", 1))
        root = self.guard_root("claude")
        before = self.home_snapshot()
        chk = self.run_sync("--check")
        self.assertNotEqual(chk.returncode, 0)
        self.assertIn(f"DRIFT {root / 'spec-kit-guard.py'} — rerun tools/sync.sh",
                      chk.stdout)
        self.assertIn(f"OK  {root / 'REGISTER.md'}", chk.stdout)
        self.assertEqual(self.home_snapshot(), before)
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("# a later kit", (root / "spec-kit-guard.py").read_text())
        entries = dict((name, sha) for sha, name in
                       (line.split(" ", 1) for line
                        in (root / LEDGER).read_text().splitlines()))
        self.assertEqual(
            entries["spec-kit-guard.py"],
            hashlib.sha256((root / "spec-kit-guard.py").read_bytes()).hexdigest())

    def test_a_foreign_guard_file_blocks_the_whole_run_before_any_write(self):
        foreign = self.guard_root("claude") / "spec-kit-guard.py"
        foreign.parent.mkdir(parents=True)
        foreign.write_text("# a hand-written script at the kit's own name\n")
        before = self.home_snapshot()
        r = self.run_sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f"REFUSE {foreign} — foreign file", r.stdout)
        self.assertIn("PREFLIGHT FAILED", r.stdout)
        self.assertEqual(self.home_snapshot(), before)
        for root in (".agents", ".claude/skills", ".zcode/commands",
                     ".zcode/spec-dev-kit"):
            self.assertFalse((self.home / root).exists(), root)

    def test_dry_run_plans_the_guard_and_writes_nothing(self):
        r = self.run_sync("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for target in self.HOMES:
            for name in self.GUARD_FILES:
                self.assertIn(f"plan  create {self.guard_root(target) / name}",
                              r.stdout)
        self.assertEqual(list(self.home.rglob("*")), [])

    def test_sync_never_touches_a_harness_settings_file(self):
        settings = {".claude/settings.json": '{"model": "sonnet"}\n',
                    ".zcode/cli/config.json": '{"theme": "dark"}\n'}
        for rel, text in settings.items():
            path = self.home / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for rel, text in settings.items():
            self.assertEqual((self.home / rel).read_text(), text)
        self.assertEqual(r.stdout.splitlines()[-2:],
                         [self.recommended("claude"), self.recommended("zcode")])

    def test_a_stale_guard_deploy_is_swept_on_ledger_proof_alone(self):
        r0 = self.run_sync()
        self.assertEqual(r0.returncode, 0, r0.stdout + r0.stderr)
        root = self.guard_root("claude")
        stale, foreign = root / "old-guard.py", root / "notes.txt"
        stale.write_text("# a file an earlier kit generated\n")
        foreign.write_text("# someone else's\n")
        ledger = root / LEDGER
        ledger.write_text(ledger.read_text() + (
            f"{hashlib.sha256(stale.read_bytes()).hexdigest()} old-guard.py\n"))
        chk = self.run_sync("--check")
        self.assertNotEqual(chk.returncode, 0)
        self.assertIn(f"STALE {stale} (deployed guard file no longer shipped "
                      "— rerun sync)", chk.stdout)
        self.assertTrue(stale.is_file())
        r = self.run_sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"clean {stale} (stale deploy)", r.stdout)
        self.assertFalse(stale.exists())
        self.assertTrue(foreign.is_file())
        self.assertNotIn("old-guard.py", ledger.read_text())


def _run_one(task):
    """Run one (ClassName, method) case; return (ClassName, method, ok,
    runner output). Module-level for spawn pickling; the child re-imports
    this file, where the __main__ guard keeps it side-effect free."""
    cls_name, method = task
    buf = io.StringIO()
    try:
        case = globals()[cls_name]
        suite = unittest.TestLoader().loadTestsFromName(method, case)
        result = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
        ok = result.wasSuccessful()
    except Exception:
        ok = False
        buf.write(traceback.format_exc())
    return cls_name, method, ok, buf.getvalue()


if __name__ == "__main__":
    # The suite is spawn-bound — each sync run is hundreds of process
    # spawns — and every test owns a private repo+HOME temp pair, so the
    # cases are order-independent: fan them out one worker per case and
    # aggregate in loader order.
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    tasks = []
    for cls_suite in suite:
        for case in cls_suite:
            cls_name, method = case.id().split(".")[-2:]
            tasks.append((cls_name, method))

    started = time.monotonic()
    workers = min(len(tasks), os.cpu_count() or 1)
    results = None
    if workers > 1:
        try:
            ctx = multiprocessing.get_context("spawn")
            with ctx.Pool(processes=workers) as pool:
                results = pool.map(_run_one, tasks)
        except OSError:
            results = None  # fall through to the serial run
    if results is None:
        results = [_run_one(task) for task in tasks]

    failed = []
    for cls_name, method, ok, out in results:
        if ok:
            lines = out.splitlines()
            print(lines[0] if lines else f"{method} (no runner output)")
        else:
            failed.append(f"{cls_name}.{method}")
            print(out.rstrip())
    print("-" * 70)
    print(f"Ran {len(results)} tests in {time.monotonic() - started:.3f}s")
    if failed:
        print("FAILED (" + ", ".join(failed) + ")")
        raise SystemExit(1)
    print("OK")
