"""Skill-level flow tests for spec-define, run through this skill's scripts.

- The intent span from a scaffolded template: the intent node is READY
  behind a done spec, and `graph.py --span intent --emit-spawns` emits
  the scout payload carrying the intent lens and the idea recorded in
  intent.md § Problem. A filled-but-red intent is re-scouted through
  `--repair intent`; nodes whose lens this package lacks are refused.
- A filled intent.md gates green through `check.py --intent-only` and
  the intent node reads done. Scouting and grilling are conversational;
  only their start and end states are mechanical.
- Telemetry from a `--run --span intent` lands in this skill's own
  store, named after the skill directory.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
GRAPH = SCRIPTS / "graph.py"
CHECK = SCRIPTS / "check.py"
INTENT_TEMPLATE = SKILL / "templates" / "intent.md"

# Identity via env so scratch commits never touch the machine's git config.
GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="scout",
               GIT_AUTHOR_EMAIL="scout@example.com",
               GIT_COMMITTER_NAME="scout",
               GIT_COMMITTER_EMAIL="scout@example.com")

FILLED_SPEC = """# Spec: demo

**Status**: draft
**Effort**: standard

## What
Grow the calculator: multiplication beside add.

## Why
Callers chain `add` calls to fake multiplication and get silent wrong
answers; one real operation removes the trap.

## FR/NFR list
- **FR-001**: The system shall multiply two integers.
"""

# A validated intake: sections grounded in the seeded repo, every question
# answered or assumed (no open marker), and the Baseline at the scouted HEAD.
FILLED_INTENT = """# Intent: demo

**Tier**: standard
**Created**: 2026-10-10
**Baseline**: v1 @ {sha}

The intake artifact for the calculator growth, scouted against the
seeded repo (one commit: `src/calc.py` ships `add` and nothing else).

## Problem
The user asked: "grow the calculator — I need multiply, not just
add." Add is the only operation today, so every product is a chain of
sums computed by hand and checked by eye.

## Audience
- A caller composing arithmetic at the REPL — chaining `add` to fake
  multiplication gives silently wrong answers today.

## Constraints
- Python stdlib only — the repo is one module with no dependencies.
- `src/calc.py` stays a single module; the repo has no package
  structure to grow into.

## Questions
- Q1 integers only, or floats too? — answered: `add` already takes
  ints and every caller passes ints.
- Q2 what on overflow? — assumed: Python ints are unbounded, so no
  clamp is specified.

## FR seeds
- **FR-001**: The system shall multiply two integers.
- **FR-002**: WHEN either operand is not an integer, the system shall
  raise TypeError.

## Handoff
Next: `/spec-design demo` — the docset (spec.md onward) is authored
there, never here. The Baseline above is what spec-design's tech
step re-baselines against.
"""



def write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def seed_repo(root: Path) -> str:
    """A one-commit git repo with a tiny src tree; returns its short HEAD sha."""
    src = root / "src"
    src.mkdir(parents=True)
    write(src / "calc.py", "def add(a, b):\n    return a + b\n")

    def g(*args):
        return subprocess.run(["git", "-C", str(root), *args],
                              capture_output=True, text=True,
                              env=GIT_ENV, check=True)

    root.mkdir(parents=True, exist_ok=True)
    g("init", "-q")
    g("add", "-A")
    g("commit", "-qm", "seed the calculator")
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "--short",
                        "HEAD"], capture_output=True, text=True,
                       env=GIT_ENV, check=True)
    return r.stdout.strip()


def scaffold_intent_dir(tmp: Path) -> tuple[Path, str]:
    """specs/demo beside the seeded repo: spec.md filled, intent.md the
    skill's template unfilled."""
    sha = seed_repo(tmp / "repo")
    specs = tmp / "specs"
    d = specs / "demo"
    d.mkdir(parents=True)
    write(d / "spec.md", FILLED_SPEC)
    write(d / "research.md",
          "not applicable — no open questions at Stage 0\n")
    write(specs / "INDEX.md", "# Specs index\n- [demo](demo/spec.md) — draft\n")
    shutil.copyfile(SKILL / "templates" / "constitution.md",
                    specs / "CONSTITUTION.md")
    shutil.copyfile(INTENT_TEMPLATE, d / "intent.md")
    return d, sha


def run_cli(script: Path, *args: str, env: dict | None = None):
    return subprocess.run([sys.executable, str(script), *args],
                          capture_output=True, text=True, timeout=300,
                          env=env)


class IntentFlowTests(unittest.TestCase):
    """The intent span, from template start to handoff gate."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="intent-flow-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)
        self.spec_dir, self.sha = scaffold_intent_dir(self._tmp)

    def state(self) -> dict:
        r = run_cli(GRAPH, str(self.spec_dir), "--state-json")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_template_intent_holds_the_node_ready_behind_a_done_spec(self):
        st = self.state()
        self.assertEqual(st["nodes"]["spec"]["state"], "done")
        intent = st["nodes"]["intent"]
        self.assertEqual(intent["state"], "READY")
        self.assertIn("unfilled template", intent["reason"])
        self.assertIn("intent", st["frontier"])

    def test_span_intent_emits_the_scout_payload_with_the_intent_lens(self):
        r = run_cli(GRAPH, str(self.spec_dir), "--span", "intent",
                    "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("role: analyst, node: intent", r.stdout)
        self.assertIn("emitted 1 payload(s)", r.stdout)
        payloads = sorted((self.spec_dir / "spawns").glob("*/analyst.md"))
        self.assertEqual(len(payloads), 1)
        text = payloads[0].read_text(encoding="utf-8")
        self.assertIn("- Model step: standard\n- Reasoning effort: medium\n",
                      text)
        self.assertIn("## Carried lens — intent ", text)
        self.assertIn("The idea: NOT RECORDED", text)

    def test_scout_payload_carries_the_idea_from_the_problem_section(self):
        intent = self.spec_dir / "intent.md"
        write(intent, intent.read_text(encoding="utf-8").replace(
            "<the problem as the user stated it>",
            "I need multiply, not just add."))
        r = run_cli(GRAPH, str(self.spec_dir), "--span", "intent",
                    "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stderr)
        text = next((self.spec_dir / "spawns").glob("*/analyst.md")) \
            .read_text(encoding="utf-8")
        payload = text.split("## Brief")[0]
        self.assertIn("The idea (intent.md § Problem, verbatim):", payload)
        self.assertIn("I need multiply, not just add.", payload)
        self.assertNotIn("verbatim beats paraphrase", payload)
        self.assertNotIn("Requirement list", payload)

    def test_red_intent_is_rescouted_alone_and_foreign_nodes_refuse(self):
        write(self.spec_dir / "intent.md",
              FILLED_INTENT.format(sha=self.sha)
              + "\n- [NEEDS CLARIFICATION: floats too?]\n")
        self.assertEqual(self.state()["nodes"]["intent"]["state"], "blocked")
        r = run_cli(GRAPH, str(self.spec_dir), "--emit-spawns",
                    "--repair", "intent")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            sorted(p.name for p in (self.spec_dir / "spawns").rglob("*.md")),
            ["analyst.md"])
        r = run_cli(GRAPH, str(self.spec_dir), "--emit-spawns",
                    "--repair", "tech")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("does not ship agents/architect.md", r.stderr)

    def test_filled_intent_gates_green_and_reads_done(self):
        write(self.spec_dir / "intent.md",
              FILLED_INTENT.format(sha=self.sha))
        r = run_cli(CHECK, str(self.spec_dir), "--intent-only")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS (0 fail)", r.stdout)
        st = self.state()
        intent = st["nodes"]["intent"]
        self.assertEqual(intent["state"], "done")
        self.assertIn("--intent-only", intent["reason"])
        # the span drained: no intent-span node is runnable anymore
        r = run_cli(GRAPH, str(self.spec_dir), "--span", "intent",
                    "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("no intent-span agent payloads to emit", r.stdout)


class IntentTelemetryTests(unittest.TestCase):
    """Events from this skill's graph.py land in a store named after the
    skill directory."""

    def test_run_records_events_under_the_derived_skill_name(self):
        with tempfile.TemporaryDirectory(prefix="intent-tel-") as td:
            tmp = Path(td)
            spec_dir, _sha = scaffold_intent_dir(tmp)
            tel = tmp / "telemetry"
            env = dict(os.environ, KIT_TELEMETRY_DIR=str(tel),
                       KIT_TELEMETRY="on")
            r = run_cli(GRAPH, str(spec_dir), "--run", "--span", "intent",
                        env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            store = tel / "spec-define.jsonl"
            self.assertTrue(store.exists(),
                            "the derived name must be spec-define's own")
            self.assertFalse((tel / "spec-to-prod.jsonl").exists())
            rows = [json.loads(ln) for ln
                    in store.read_text(encoding="utf-8").splitlines()
                    if ln.strip()]
            self.assertTrue(rows)
            for row in rows:
                self.assertEqual(row["skill"], "spec-define")
            waves = [row for row in rows if row["event"] == "wave"]
            self.assertEqual(len(waves), 1)
            self.assertEqual(waves[0]["payload"]["roles"], ["intent"])
            self.assertEqual(waves[0]["payload"]["payloads"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
