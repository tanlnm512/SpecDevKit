"""Tests for scripts/graph.py — the frontier engine.

graph.py derives the workflow state from doc state alone: each node is
done/READY/blocked/gate:undetermined/SKIPPED with a reason, plus a frontier
wave of the READY nodes, loop-edge statuses, task counts, and a git line that
degrades to `SKIPPED (not a git repo)` in this non-git workspace. Fixtures are
scaffold.sh plus minimal writes, or mutated copies of examples/mini-spec (never
the original). --state-json is the oracle for node-state assertions;
report, exit-code and JSON-shape assertions go through the real CLI subprocess.
Executor modes (--emit-spawns/--run) are covered in the executor section.
"""

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
GRAPH = SCRIPTS / "graph.py"
SCAFFOLD = SCRIPTS / "scaffold.sh"
FIXTURE = SKILL / "examples" / "mini-spec" / "specs" / "mini-spec"
FIXTURE_REPO = SKILL / "examples" / "mini-spec" / "repo"

_spec = importlib.util.spec_from_file_location("graph", GRAPH)
graph = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(graph)

import _approval  # noqa: E402


def write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def scaffold(tmp: Path, name: str = "demo") -> Path:
    r = subprocess.run(["bash", str(SCAFFOLD), "--tier", "full", name,
                        str(tmp)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return tmp / "specs" / name


def copy_fixture(tmp: Path, name: str = "demo") -> Path:
    """A mutated-copy fixture: mini-spec docset + the repo it cites, so
    § Code state's file:symbol:line evidence stays real under the tmp repo
    root."""
    (tmp / "specs").mkdir(parents=True, exist_ok=True)
    dst = tmp / "specs" / name
    shutil.copytree(FIXTURE, dst)
    shutil.copytree(FIXTURE_REPO, tmp / "repo")
    return dst


def spec_only(tmp: Path, name: str = "demo") -> Path:
    """A filled spec.md and nothing else."""
    d = scaffold(tmp, name)
    write(d / "spec.md", (FIXTURE / "spec.md").read_text(encoding="utf-8"))
    for f in ("plan.md", "tech-spec.md", "task.md", "test.md"):
        (d / f).unlink()
    return d


REAL_QUESTIONS = ("- Q1 how to name the operation — **source**: "
                  "https://example.com/naming · relevance: direct · "
                  "confidence: high\n")

REAL_OPTIONS = "- demo choice — candidates: a or b, one-line trade-off\n"


def write_research(spec_dir: Path, questions: str = REAL_QUESTIONS,
                   options: str = REAL_OPTIONS) -> None:
    """Replace tech-spec.md's shipped skip form with real research content
    (the gate's `run` resolution) — the section is the record's only home."""
    p = spec_dir / "tech-spec.md"
    t = p.read_text(encoding="utf-8")
    t = t.replace("not applicable — no open questions at Stage 0\n",
                  questions).replace("None — <why>\n", options)
    write(p, t)


def open_research_section(spec_dir: Path) -> None:
    """Strip tech-spec.md's skip form — the full-tier draft-from-intent
    scaffold state, whose gate reads undetermined."""
    p = spec_dir / "tech-spec.md"
    t = p.read_text(encoding="utf-8")
    t = t.replace("not applicable — no open questions at Stage 0\n\n",
                  "").replace("None — <why>\n", "")
    write(p, t)


SKIP_SECTION_BODY = ("## Questions & options\n\n### Questions\n"
                     "not applicable — no open questions at Stage 0\n\n"
                     "### Options summary\n"
                     "None — no open choices at this stage\n")

SKIP_SECTION = f"# Tech Spec: demo\n\n{SKIP_SECTION_BODY}"

# A minimal grounding that passes `check.py --code-state-only`: a Baseline
# header and one Code state item citing no file:symbol:line.
GROUNDED_BODY = ("**Baseline**: demo v1 @ 3fa9c21\n\n## Code state\n```\n"
                 'item S1: "multiply is absent"\n'
                 "  evidence:   none — greenfield\n"
                 "  status:     TODO\n"
                 "  verify:     python3 -c 'print(1)'\n```\n\n")


def record_approval(spec_dir: Path) -> None:
    """The approve gate's two records: the contract review carrying the
    docset fingerprint, then the owner's signed freeze."""
    approvals = spec_dir / "approvals"
    approvals.mkdir(exist_ok=True)
    write(approvals / "review.md",
          "# Contract review\n\nDocset fingerprint: "
          f"{graph.freeze.docset_fingerprint(spec_dir)}\n\n"
          "tools: Read, Grep, Glob\n"
          "digest: BLOCK 0 · WARN 0 · NIT 0 · worst none\n")
    _approval.approve(spec_dir, review=str(approvals / "review.md"),
                      force=True)


def set_status(spec_dir: Path, word: str) -> None:
    """Flip the lifecycle Status; an approved-or-later word is recorded
    the way the approve gate does it, never as a bare Status flip."""
    p = spec_dir / "spec.md"
    write(p, p.read_text(encoding="utf-8").replace(
        "**Status**: draft", f"**Status**: {word}"))
    if word in graph.APPROVED_AND_LATER:
        record_approval(spec_dir)


APPROVED_TASKS = """# Tasks: demo

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)
Status reflects code state per [tech-spec.md](tech-spec.md) § Code state, not intent.

## Burndown
| Phase | Total | Done | Verified |
|-------|-------|------|----------|
| 1     | 3     | 0 |          |
| **Σ** | 3     | 0 |          |

## Phase 1: land the feature (FR-001, FR-002)
- [ ] T001 [P] implement multiply in `repo/calc.py` (FR-001)
- [ ] T002 (after T001) wire the caller `repo/test_calc.py` (FR-001)
  - Proves: TC-001
- [ ] T003 (fix 5/5) rescue the stalled refactor (FR-002)
  - Proves: TC-002

## Conventions
- `- [ ]` todo · `(in-progress)` claimed · `- [x]` done + proof note
- Every task cites its FR-###; tasks with no FR are scope creep
"""

TICKED_T1_TASKS = APPROVED_TASKS.replace(
    "- [ ] T001 [P] implement multiply in `repo/calc.py` (FR-001)",
    "- [x] T001 [P] implement multiply in `repo/calc.py` (FR-001)\n"
    "      done 2026-09-08 — python3 -m pytest repo/test_calc.py green",
).replace("| 1     | 3     | 0 |", "| 1     | 3     | 1 |").replace(
    "| **Σ** | 3     | 0 |", "| **Σ** | 3     | 1 |")

IMPLEMENTED_T1_TASKS = APPROVED_TASKS.replace(
    "- [ ] T001 [P] implement multiply in `repo/calc.py` (FR-001)",
    "- [ ] T001 [P] (implemented) implement multiply in `repo/calc.py` "
    "(FR-001)",
)

IMPLEMENTED_ALL_TASKS = APPROVED_TASKS.replace(
    "- [ ] T001 [P] implement multiply in `repo/calc.py` (FR-001)",
    "- [ ] T001 [P] (implemented) implement multiply in `repo/calc.py` "
    "(FR-001)",
).replace(
    "- [ ] T002 (after T001) wire the caller `repo/test_calc.py` (FR-001)",
    "- [ ] T002 (after T001) (implemented) wire the caller "
    "`repo/test_calc.py` (FR-001)",
).replace(
    "- [ ] T003 (fix 5/5) rescue the stalled refactor (FR-002)",
    "- [ ] T003 (fixed 4/5) (implemented) rescue the stalled refactor "
    "(FR-002)",
)

MIXED_LANDED_TASKS = APPROVED_TASKS.replace(
    "- [ ] T001 [P] implement multiply in `repo/calc.py` (FR-001)",
    "- [x] T001 [P] implement multiply in `repo/calc.py` (FR-001)\n"
    "      done 2026-09-08 — python3 -m pytest repo/test_calc.py green",
).replace(
    "- [ ] T002 (after T001) wire the caller `repo/test_calc.py` (FR-001)",
    "- [ ] T002 (after T001) (implemented) wire the caller "
    "`repo/test_calc.py` (FR-001)",
).replace(
    "- [ ] T003 (fix 5/5) rescue the stalled refactor (FR-002)",
    "- [ ] ~~T003~~ (fix 5/5) rescue the stalled refactor (FR-002) — "
    "dropped",
).replace("| 1     | 3     | 0 |", "| 1     | 3     | 1 |").replace(
    "| **Σ** | 3     | 0 |", "| **Σ** | 3     | 1 |")

CLAIMED_T1_TASKS = APPROVED_TASKS.replace(
    "- [ ] T001 [P] implement multiply in `repo/calc.py` (FR-001)",
    "- [ ] T001 [P] (in-progress) implement multiply in `repo/calc.py` "
    "(FR-001)",
)

STRUCK_DEP_TASKS = """# Tasks: demo

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)
Status reflects code state per [tech-spec.md](tech-spec.md) § Code state, not intent.

## Burndown
| Phase | Total | Done | Verified |
|-------|-------|------|----------|
| 1     | 3     | 0 |          |
| **Σ** | 3     | 0 |          |

## Phase 1: land the feature (FR-001, FR-002)
- [ ] ~~T001~~ [P] implement multiply in `repo/calc.py` (FR-001) — dropped
- [ ] T002 (after T001) wire the caller `repo/test_calc.py` (FR-001)
  - Proves: TC-001
- [ ] T003 (after T099) rescue the stalled refactor (FR-002)
  - Proves: TC-002

## Conventions
- `- [ ]` todo · `(in-progress)` claimed · `- [x]` done + proof note
- Every task cites its FR-###; tasks with no FR are scope creep
"""

DONE_TASKS = """# Tasks: demo

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)
Status reflects code state per [tech-spec.md](tech-spec.md) § Code state, not intent.

## Burndown
| Phase | Total | Done | Verified |
|-------|-------|------|----------|
| 1     | 2     | 2 |          |
| **Σ** | 2     | 2 |          |

## Phase 1: multiply lands (FR-001, FR-002)
- [x] T001 [P] implement multiply in `repo/calc.py` (FR-001, FR-002)
      done 2026-09-08 — python3 -m pytest repo/test_calc.py green
- [x] T002 [P] add multiply tests to `repo/test_calc.py` (FR-001, FR-002)
      done 2026-09-08 — python3 -m pytest repo/test_calc.py green
  - Proves: TC-001, TC-002

## Conventions
- `- [ ]` todo · `(in-progress)` claimed · `- [x]` done + proof note
"""

def done_fixture(tmp: Path) -> Path:
    """All tasks ticked with proof notes and Status: done; archive is the frontier."""
    d = copy_fixture(tmp)
    set_status(d, "done")
    write(d / "task.md", DONE_TASKS)
    return d


def compute(spec_dir, repo=None):
    return graph.compute_state(Path(spec_dir), repo)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(GRAPH), *[str(a) for a in args]],
        capture_output=True, text=True, timeout=300)


def frontier_of(state):
    return state["frontier"]


def dir_checksum(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(root)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()


class Graph001EmptyScaffoldTests(unittest.TestCase):
    """Filled spec.md only: qa READY (it reads spec.md alone), the gate
    undetermined so tech waits on research, downstream blocked, frontier
    = [qa]."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph001-"))
        cls.spec_dir = spec_only(cls._tmp)
        cls.state = compute(cls.spec_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_frontier_is_qa_only(self):
        self.assertEqual(frontier_of(self.state), ["qa"])

    def test_node_states_match_the_contract(self):
        n = self.state["nodes"]
        self.assertEqual(n["spec"]["state"], "done")
        self.assertEqual(n["clarify"]["state"], "done")
        self.assertEqual(n["research-gate"]["state"], "gate:undetermined")
        self.assertEqual(n["research"]["state"], "blocked")
        self.assertEqual(n["qa"]["state"], "READY")
        for name in ("tech", "plan", "tasks", "verify", "approve",
                     "execute", "tick-commit", "archive"):
            self.assertEqual(n[name]["state"], "blocked", name)

    def test_blocked_reasons_name_the_unmet_predecessor(self):
        n = self.state["nodes"]
        self.assertIn("research", n["tech"]["reason"])
        self.assertIn("tech", n["plan"]["reason"])
        self.assertIn("plan", n["tasks"]["reason"])
        self.assertIn("qa", n["tasks"]["reason"])
        self.assertIn("verify", n["approve"]["reason"])

    def test_default_report_and_gate_pause(self):
        r = run_cli(self.spec_dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("gate:undetermined", r.stdout)
        self.assertIn("qa", r.stdout)


class Graph002GroundingWaveTests(unittest.TestCase):
    """qa is READY from spec alone; tech waits on the undetermined gate;
    real research unblocks tech, and plan waits on tech."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph002-"))
        spec_doc = (FIXTURE / "spec.md").read_text(encoding="utf-8")

        def filled(tmp, name):
            d = scaffold(tmp, name)
            write(d / "spec.md", spec_doc)
            return d

        # the full-tier draft-from-intent shape: the scaffold strips the
        # skip form, so the section is open and the gate undetermined
        before_dir = filled(cls._tmp, "before")
        open_research_section(before_dir)
        cls.before = compute(before_dir)
        # the fresh-scaffold shape: the shipped skip form is replaced by
        # real questions — the `run` resolution, tech-spec still unfilled
        after_dir = filled(cls._tmp, "after")
        write_research(after_dir)
        cls.after = compute(after_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_qa_ready_tech_blocked_on_research(self):
        n = self.before["nodes"]
        self.assertEqual(n["qa"]["state"], "READY")
        self.assertEqual(n["tech"]["state"], "blocked")
        self.assertIn("research", n["tech"]["reason"])
        self.assertEqual(n["plan"]["state"], "blocked")
        self.assertEqual(sorted(frontier_of(self.before)), ["qa"])

    def test_real_research_unblocks_tech_not_plan(self):
        n = self.after["nodes"]
        self.assertEqual(n["research"]["state"], "done")
        self.assertEqual(n["research-gate"]["state"], "done")
        self.assertIn("run", n["research-gate"]["reason"])
        self.assertEqual(n["tech"]["state"], "READY")
        self.assertIn("tech", n["plan"]["reason"])
        self.assertEqual(sorted(frontier_of(self.after)), ["qa", "tech"])


class QuotedEvidenceCodeStateTests(unittest.TestCase):
    """A Code state whose verbatim evidence quotes placeholder-shaped
    source lines keeps tech done — quoted spans carry citations, not
    template residue."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph-quote-"))
        cls.spec_dir = copy_fixture(cls._tmp)
        cls.tech = (FIXTURE / "tech-spec.md").read_text(encoding="utf-8")
        write(cls.spec_dir / "tech-spec.md", cls.tech +
              '\n  evidence:   templates/design-spec.md:15 '
              '"- Selected: <angle or blend>" :16 "<persona>"\n')

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_quoted_placeholder_evidence_keeps_tech_done(self):
        state = compute(self.spec_dir)
        self.assertEqual(state["nodes"]["tech"]["state"], "done")

    def test_unquoted_placeholder_still_blocks_tech(self):
        write(self.spec_dir / "tech-spec.md",
              self.tech + "\nsee <persona> above\n")
        state = compute(self.spec_dir)
        self.assertNotEqual(state["nodes"]["tech"]["state"], "done")


class Graph003SkipMarkerTests(unittest.TestCase):
    """The em-dash skip marker — shipped pre-filled in the scaffolded
    tech-spec's section — resolves the gate as skip: research reads
    SKIPPED (not blocked), tech goes READY beside qa."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph003-"))
        cls.spec_dir = scaffold(cls._tmp)
        write(cls.spec_dir / "spec.md",
              (FIXTURE / "spec.md").read_text(encoding="utf-8"))
        # the shipped skip form IS the marker path: assert it byte-exact
        self_marker = "not applicable — no open questions at Stage 0"
        tech = (cls.spec_dir / "tech-spec.md").read_text(encoding="utf-8")
        questions = tech.split("\n### Questions\n", 1)[1].split(
            "\n### Options summary", 1)[0]
        assert self_marker in questions
        cls.state = compute(cls.spec_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_research_is_skipped_not_blocked(self):
        n = self.state["nodes"]
        self.assertEqual(n["research"]["state"], "SKIPPED")
        self.assertEqual(n["research-gate"]["state"], "done")
        self.assertIn("skip", n["research-gate"]["reason"])
        self.assertEqual(n["tech"]["state"], "READY")
        self.assertEqual(sorted(frontier_of(self.state)), ["qa", "tech"])


GREEN_INTENT = (
    "# Intent: demo\n"
    "\n"
    "**Baseline**: intent v1 @ 3fa9c21\n"
    "\n"
    "## Problem\n"
    "Users cannot multiply integers.\n"
    "\n"
    "## Audience\n"
    "- Calculator users chaining add calls.\n"
    "\n"
    "## Constraints\n"
    "- Stdlib only.\n"
    "\n"
    "## Questions\n"
    "- who is the audience — answered: calculator users.\n"
    "\n"
    "## FR seeds\n"
    "- **FR-001**: The system shall multiply two integers.\n"
)

RED_INTENT = (
    "# Intent: demo\n"
    "\n"
    "## Problem\n"
    "No baseline header — the scout pass was never recorded.\n"
)

TINY_SPEC = (
    "# Spec: demo\n"
    "\n"
    "**Status**: draft\n"
    "**Tier**: tiny\n"
    "**Effort**: standard\n"
    "**Created**: 2026-10-10\n"
    "\n"
    "## What\n"
    "A demo capability proving the one-file contract.\n"
    "\n"
    "## Why\n"
    "The intent node must skip at the thin floor too.\n"
    "\n"
    "## Requirements\n"
    "- **FR-001**: The system shall greet the named user.\n"
    "\n"
    "## Tasks\n"
    "\n"
    "- [ ] T001 add the greeting module (FR-001) [P]\n"
    "  - Touches: `src/greet.py`\n"
    "  - Accept: `python3 -c \"assert True\"`\n"
    "\n"
    "## Evidence\n"
)


class IntentNodeTests(unittest.TestCase):
    """The intent node between spec and authoring: absent reads SKIPPED and
    the graph is otherwise unchanged (no new blockers; authoring readiness
    and the frontier keep their pre-intent values); present-but-red reads
    BLOCKED naming the failing check with tech and qa waiting on it;
    present-and-green reads DONE and authoring proceeds; an unfilled
    intent.md is READY for the scout."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="graphintent-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)

    def test_absent_intent_skipped_and_legacy_graph_unchanged(self):
        s = compute(spec_only(self._tmp))
        n = s["nodes"]
        self.assertEqual(n["intent"]["state"], "SKIPPED")
        self.assertIn("legacy path", n["intent"]["reason"])
        self.assertEqual(n["qa"]["state"], "READY")
        self.assertEqual(s["frontier"], ["qa"])
        data = {(e["from"], e["to"]) for e in s["edges"]
                if e["kind"] == "data"}
        self.assertIn(("spec", "intent"), data)
        self.assertIn(("intent", "tech"), data)
        self.assertIn(("intent", "qa"), data)
        self.assertNotIn(("spec", "tech"), data)

    def test_green_fixture_docset_unchanged_by_the_skipped_node(self):
        s = compute(copy_fixture(self._tmp))
        self.assertEqual(s["nodes"]["intent"]["state"], "SKIPPED")
        self.assertEqual(s["nodes"]["tech"]["state"], "done")
        self.assertEqual(s["frontier"], ["approve"])

    def test_red_intent_blocks_naming_the_failing_check(self):
        d = spec_only(self._tmp)
        write(d / "intent.md", RED_INTENT)
        s = compute(d)
        n = s["nodes"]
        self.assertEqual(n["intent"]["state"], "blocked")
        self.assertIn("check.py --intent-only exits 1",
                      n["intent"]["reason"])
        for name in ("tech", "qa"):
            self.assertEqual(n[name]["state"], "blocked", name)
            self.assertIn("waiting on: intent", n[name]["reason"])
        self.assertEqual(s["frontier"], [])

    def test_green_intent_done_authoring_proceeds(self):
        d = spec_only(self._tmp)
        write(d / "intent.md", GREEN_INTENT)
        s = compute(d)
        n = s["nodes"]
        self.assertEqual(n["intent"]["state"], "done")
        self.assertIn("--intent-only", n["intent"]["reason"])
        self.assertEqual(n["qa"]["state"], "READY")
        self.assertEqual(s["frontier"], ["qa"])

    def test_unfilled_intent_ready_and_emits_the_scout_payload(self):
        d = spec_only(self._tmp)
        write(d / "intent.md", "# Intent: demo\n\naudience: <who is it for>\n")
        s = compute(d)
        self.assertEqual(s["nodes"]["intent"]["state"], "READY")
        self.assertEqual(s["frontier"], ["intent"])
        self.assertEqual(s["nodes"]["qa"]["state"], "blocked")
        self.assertEqual(graph.AGENT_BRIEFS["intent"],
                         ("analyst", "analyst.md", "intent"))
        r = run_cli(d, "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stderr)
        payload = d / "spawns" / "wave-1" / "analyst.md"
        self.assertTrue(payload.exists())
        text = payload.read_text(encoding="utf-8")
        self.assertIn("node intent", text)
        self.assertNotIn("## Carried lens — intent", text)

    def test_tiny_contract_review_names_only_the_one_file_contract(self):
        d = scaffold(self._tmp)
        write(d / "spec.md", TINY_SPEC)
        r = run_cli(d, "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stderr)
        payload = next(d.glob("spawns/*/reviewer-contract.md")).read_text(
            encoding="utf-8").split("## Brief")[0]
        self.assertIn("Tier: tiny", payload)
        self.assertNotIn("Read spec.md, plan.md", payload)
        # tiny tier waives the contract-review record
        self.assertNotIn("review.md", graph.find_pause(compute(d))[1])

    def test_absent_intent_skips_at_tiny_tier_too(self):
        d = scaffold(self._tmp)
        write(d / "spec.md", TINY_SPEC)
        s = compute(d)
        n = s["nodes"]
        self.assertEqual(n["intent"]["state"], "SKIPPED")
        self.assertIn("legacy path", n["intent"]["reason"])
        for name in ("tech", "plan", "qa", "tasks"):
            self.assertEqual(n[name]["state"], "SKIPPED", name)


class Graph004ExecuteFrontierTests(unittest.TestCase):
    """Per-task readiness: deps chain (T002 after T001), fix-cap (T003 at 5/5)
    surfaced for adjudication, ticking T1 unblocks T2."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph004-"))
        cls.spec_dir = copy_fixture(cls._tmp)
        set_status(cls.spec_dir, "approved")
        write(cls.spec_dir / "task.md", APPROVED_TASKS)
        cls.state = compute(cls.spec_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def tasks(self, state):
        return {t["id"]: t for t in state["nodes"]["execute"]["tasks"]}

    def test_execute_ready_with_per_task_frontier(self):
        n = self.state["nodes"]
        self.assertEqual(n["approve"]["state"], "done")
        self.assertEqual(n["execute"]["state"], "READY")
        self.assertEqual(frontier_of(self.state), ["execute"])

    def test_runnable_blocked_and_cap_states(self):
        t = self.tasks(self.state)
        self.assertEqual(t["T001"]["state"], "runnable")
        self.assertEqual(t["T002"]["state"], "blocked")
        self.assertIn("T001", t["T002"]["reason"])
        self.assertEqual(t["T003"]["state"], "at-fix-cap")
        self.assertIn("5/5", t["T003"]["reason"])

    def test_a_single_task_wave_still_names_its_task(self):
        items = graph.frontier_payloads(
            self.state, self.spec_dir, self.spec_dir.parent.parent)
        self.assertEqual(
            [i["filename"] for i in items if i["node"] == "execute"],
            ["implementer-T001.md"])

    def test_the_developer_payload_carries_the_work_type(self):
        entry = graph.specstate.task_entries(
            (self.spec_dir / "task.md").read_text(encoding="utf-8"))[0]
        payload = graph.input_payload_for(
            "execute", self.spec_dir, self.spec_dir.parent.parent, entry)
        self.assertIn("- Work type: `**Type**: feature`", payload)

    def test_cap_task_is_not_runnable_and_counted(self):
        self.assertEqual(self.state["counts"]["at-fix-cap"], 1)
        self.assertEqual(self.state["counts"]["todo"], 3)

    def test_ticking_t1_unblocks_t2(self):
        write(self.spec_dir / "task.md", TICKED_T1_TASKS)
        state = compute(self.spec_dir)
        t = self.tasks(state)
        self.assertEqual(t["T002"]["state"], "runnable")
        self.assertEqual(t["T001"]["state"], "ticked")
        self.assertEqual(state["counts"]["ticked"], 1)
        self.assertEqual(state["counts"]["todo"], 2)

    def test_directory_and_glob_overlap_surfaces_wave_note(self):
        tasks = """# Tasks

## Phase 1
- [ ] T001 [P] first (FR-001)
  - Touches:
    - `src/module/`
- [ ] T002 [P] second (FR-001)
  - Touches:
    - `src/*.py`
"""
        ts = {t["id"]: t for t in graph.task_frontier(
            graph.specstate.task_entries(tasks))}
        self.assertIn("T002", ts["T001"]["note"])


class StruckDepFrontierTests(unittest.TestCase):
    """The canonical dropped form `- [ ] ~~T###~~ …` parses id=None, but a
    struck dep still counts as satisfied: a dependent of a struck task is
    runnable, and only a dep matching no entry at all reads 'not defined'."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graphstruck-"))
        cls.spec_dir = copy_fixture(cls._tmp)
        set_status(cls.spec_dir, "approved")
        write(cls.spec_dir / "task.md", STRUCK_DEP_TASKS)
        cls.state = compute(cls.spec_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_dependent_of_struck_task_is_runnable(self):
        ts = self.state["nodes"]["execute"]["tasks"]
        struck = [t for t in ts if t["state"] == "struck"]
        self.assertEqual(len(struck), 1)
        # The parser pins the root cause: the struck entry carries id=None.
        self.assertIsNone(struck[0]["id"])
        by_id = {t["id"]: t for t in ts if t["id"]}
        self.assertEqual(by_id["T002"]["state"], "runnable")
        self.assertIn("deps satisfied", by_id["T002"]["reason"])

    def test_undefined_dep_keeps_distinct_reason(self):
        ts = self.state["nodes"]["execute"]["tasks"]
        by_id = {t["id"]: t for t in ts if t["id"]}
        self.assertEqual(by_id["T003"]["state"], "blocked")
        self.assertIn("dependency not defined in task.md: T099",
                      by_id["T003"]["reason"])

    def test_struck_counted_and_execute_ready(self):
        self.assertEqual(self.state["counts"]["struck"], 1)
        self.assertEqual(frontier_of(self.state), ["execute"])


class ImplementedDepFrontierTests(unittest.TestCase):
    """An `(after T###)` dependency is satisfied by a landed
    upstream — `(implemented)` (unticked) releases its dependent the same
    way a ticked or struck one does, while a merely claimed (in-progress)
    upstream still blocks. Landing is not ticking: the release happens
    with counts.ticked at zero."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graphimpl-"))
        cls.impl_dir = copy_fixture(cls._tmp / "impl")
        set_status(cls.impl_dir, "approved")
        write(cls.impl_dir / "task.md", IMPLEMENTED_T1_TASKS)
        cls.impl_state = compute(cls.impl_dir)
        cls.claimed_dir = copy_fixture(cls._tmp / "claimed")
        set_status(cls.claimed_dir, "approved")
        write(cls.claimed_dir / "task.md", CLAIMED_T1_TASKS)
        cls.claimed_state = compute(cls.claimed_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def tasks(self, state):
        return {t["id"]: t for t in state["nodes"]["execute"]["tasks"]}

    def test_implemented_dependency_releases_dependent(self):
        t = self.tasks(self.impl_state)
        self.assertEqual(t["T002"]["state"], "runnable")
        self.assertIn("deps satisfied", t["T002"]["reason"])

    def test_claimed_dependency_still_blocks(self):
        t = self.tasks(self.claimed_state)
        self.assertEqual(t["T001"]["state"], "claimed")
        self.assertEqual(t["T002"]["state"], "blocked")
        self.assertIn("waiting on T001", t["T002"]["reason"])


class ImplementedExecuteCompletionTests(unittest.TestCase):
    """When every non-dropped task is `(implemented)`
    (unticked), execute is done and the graph sits directly at the
    tick-commit human gate (the prove-and-tick pause — Status is not done,
    so the gate is still open). An implemented entry is its own per-task
    state — never re-spawned as runnable — and counts separately from
    todo; mixed landing (ticked + implemented + struck) completes execute
    too."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graphimpl3-"))
        cls.impl_dir = implemented_fixture(cls._tmp / "impl")
        cls.impl_state = compute(cls.impl_dir)
        cls.mixed_dir = copy_fixture(cls._tmp / "mixed")
        set_status(cls.mixed_dir, "approved")
        write(cls.mixed_dir / "task.md", MIXED_LANDED_TASKS)
        cls.mixed_state = compute(cls.mixed_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def tasks(self, state):
        return {t["id"]: t for t in state["nodes"]["execute"]["tasks"]}

    def test_execute_done_without_any_tick(self):
        n = self.impl_state["nodes"]
        self.assertEqual(n["execute"]["state"], "done")
        self.assertIn("implemented", n["execute"]["reason"])

    def test_implemented_tasks_are_their_own_state(self):
        t = self.tasks(self.impl_state)
        for tid in ("T001", "T002", "T003"):
            self.assertEqual(t[tid]["state"], "implemented", tid)
        self.assertNotIn(t["T003"]["state"], ("runnable", "at-fix-cap"),
                         "landed work is neither re-spawned nor adjudicated")

    def test_counts_carry_implemented_separately_from_todo(self):
        c = self.impl_state["counts"]
        self.assertEqual(c["implemented"], 3)
        self.assertEqual(c["todo"], 0)
        self.assertEqual(c["ticked"], 0)
        self.assertEqual(c["claimed"], 0)

    def test_tick_commit_is_the_next_transition(self):
        pause = graph.find_pause(self.impl_state)
        self.assertIsNotNone(pause)
        self.assertEqual(pause[0], "tick-commit")
        self.assertIn("prove and tick", pause[1])
        self.assertIn("audit.py proofs", pause[1])
        self.assertIn("regression", pause[1])
        r = run_cli(self.impl_dir, "--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("AWAITING HUMAN: tick-commit", r.stdout)
        self.assertNotIn("implementer", r.stdout)

    def test_mixed_landing_completes_execute(self):
        n = self.mixed_state["nodes"]
        self.assertEqual(n["execute"]["state"], "done")
        c = self.mixed_state["counts"]
        self.assertEqual((c["ticked"], c["implemented"], c["struck"]),
                         (1, 1, 1))
        self.assertEqual(c["todo"], 0)


class Graph005LifecycleTests(unittest.TestCase):
    """Draft → approve is the frontier's human gate; approved →
    execute eligible; done status with every task ticked reads tick-commit
    done (the explicit non-git skip) and archive becomes the frontier.
    The lifecycle Status shows in report and JSON throughout."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph005-"))
        cls.draft = copy_fixture(cls._tmp / "a")
        write(cls.draft / "task.md", APPROVED_TASKS)  # crafted while draft
        cls.draft_state = compute(cls.draft)
        cls.approved = copy_fixture(cls._tmp / "b")
        set_status(cls.approved, "approved")
        write(cls.approved / "task.md", APPROVED_TASKS)
        cls.approved_state = compute(cls.approved)
        cls.done_dir = done_fixture(cls._tmp / "c")
        cls.done_state = compute(cls.done_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_draft_hold_at_approve(self):
        n = self.draft_state["nodes"]
        self.assertEqual(self.draft_state["status"], "draft")
        self.assertEqual(n["verify"]["state"], "done")
        self.assertEqual(n["approve"]["state"], "READY")
        self.assertIn("approve", frontier_of(self.draft_state))
        self.assertEqual(n["execute"]["state"], "blocked")
        self.assertIn("approve", n["execute"]["reason"])

    def test_bare_status_flip_never_opens_execute(self):
        # Status: approved with no freeze record is not an approval
        d = copy_fixture(self._tmp / "flip")
        write(d / "task.md", APPROVED_TASKS)
        write(d / "spec.md", (d / "spec.md").read_text(encoding="utf-8")
              .replace("**Status**: draft", "**Status**: approved"))
        n = compute(d)["nodes"]
        self.assertEqual(n["approve"]["state"], "blocked")
        self.assertIn("without the approval freeze", n["approve"]["reason"])
        self.assertEqual(n["verify"]["state"], "blocked")
        self.assertEqual(n["execute"]["state"], "blocked")
        r = run_cli(d, "--run", "--span", "execute")
        self.assertEqual(r.returncode, graph.SPAN_REFUSED_EXIT, r.stdout)
        self.assertIn("blocking gate approve", r.stdout)

    def test_approved_unblocks_execute(self):
        n = self.approved_state["nodes"]
        self.assertEqual(self.approved_state["status"], "approved")
        self.assertEqual(n["approve"]["state"], "done")
        self.assertEqual(n["execute"]["state"], "READY")
        self.assertIn("execute", frontier_of(self.approved_state))

    def test_done_status_completes_tick_commit_to_archive(self):
        n = self.done_state["nodes"]
        self.assertEqual(self.done_state["status"], "done")
        self.assertEqual(n["execute"]["state"], "done")
        self.assertEqual(n["tick-commit"]["state"], "done")
        self.assertIn("SKIPPED (not a git repo)", n["tick-commit"]["reason"])
        self.assertEqual(n["archive"]["state"], "READY")
        self.assertEqual(frontier_of(self.done_state), ["archive"])

    def test_status_line_in_reports(self):
        r = run_cli(self._tmp / "c" / "specs" / "demo", "--state-json")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["status"], "done")


class Graph006ClarifyHoldTests(unittest.TestCase):
    """An open NEEDS CLARIFICATION marker holds the whole frontier at clarify;
    removing the marker restores the filled-spec state."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="graph006-"))
        self.spec_dir = spec_only(self._tmp)
        spec = (FIXTURE / "spec.md").read_text(encoding="utf-8")
        write(self.spec_dir / "spec.md",
              spec + "\nNEEDS CLARIFICATION: how should X behave?\n")
        self.held = compute(self.spec_dir)
        write(self.spec_dir / "spec.md", spec)
        self.cleared = compute(self.spec_dir)

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_frontier_holds_at_clarify(self):
        n = self.held["nodes"]
        self.assertEqual(n["spec"]["state"], "blocked")
        self.assertIn("NEEDS CLARIFICATION", n["spec"]["reason"])
        self.assertEqual(n["clarify"]["state"], "READY")
        self.assertEqual(frontier_of(self.held), ["clarify"])
        self.assertEqual(n["qa"]["state"], "blocked")

    def test_no_agent_node_scheduled_while_open(self):
        for name in ("tech", "plan", "qa", "tasks"):
            self.assertEqual(self.held["nodes"][name]["state"], "blocked", name)

    def test_a_templates_example_markers_are_never_put_to_the_user(self):
        d = scaffold(self._tmp / "template")
        state = compute(d)
        self.assertEqual(state["nodes"]["clarify"]["state"], "blocked")
        self.assertIsNone(graph.find_pause(state))
        r = run_cli(d, "--run", "--span", "shape")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("AWAITING: spec.md is still the unfilled template",
                      r.stdout)
        self.assertNotIn("clarify", r.stdout)

    def test_resolving_returns_to_graph001(self):
        n = self.cleared["nodes"]
        self.assertEqual(n["spec"]["state"], "done")
        self.assertEqual(n["clarify"]["state"], "done")
        self.assertEqual(frontier_of(self.cleared), ["qa"])


class Graph007StateJsonShapeTests(unittest.TestCase):
    """--state-json is valid JSON with the machine-readable keys
    later asserts consume — on empty, mid-pipeline, and approved states."""

    def test_valid_json_with_required_keys(self):
        tmp = Path(tempfile.mkdtemp(prefix="graph007-"))
        try:
            fixtures = [spec_only(tmp / "a"),
                        copy_fixture(tmp / "b")]
            approved = copy_fixture(tmp / "c")
            set_status(approved, "approved")
            write(approved / "task.md", APPROVED_TASKS)
            fixtures.append(approved)
            for d in fixtures:
                r = subprocess.run(
                    [sys.executable, str(GRAPH), str(d), "--state-json"],
                    capture_output=True, text=True, timeout=300)
                self.assertEqual(r.returncode, 0, r.stderr)
                piped = subprocess.run(
                    [sys.executable, "-m", "json.tool"],
                    input=r.stdout, capture_output=True, text=True)
                self.assertEqual(piped.returncode, 0, piped.stderr)
                s = json.loads(r.stdout)
                for key in ("nodes", "edges", "frontier", "loops", "counts",
                            "git", "status"):
                    self.assertIn(key, s, f"{d}: missing {key}")
                for name, node in s["nodes"].items():
                    self.assertIn(node["state"],
                                  ("done", "READY", "blocked",
                                   "gate:undetermined", "SKIPPED"), name)
                    self.assertTrue(node["reason"], name)
                self.assertEqual(
                    sorted(s["counts"]),
                    ["at-fix-cap", "claimed", "implemented", "struck",
                     "ticked", "todo"])
                self.assertIn("available", s["git"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Graph008MermaidTests(unittest.TestCase):
    """--mermaid renders the live state graph — state classes,
    dotted conditional/loop edges, and output that differs per fixture."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph008-"))
        cls.empty = spec_only(cls._tmp / "a")
        cls.approved = copy_fixture(cls._tmp / "b")
        set_status(cls.approved, "approved")
        write(cls.approved / "task.md", APPROVED_TASKS)
        cls.empty_out = run_cli(cls.empty, "--mermaid").stdout
        cls.approved_out = run_cli(cls.approved, "--mermaid").stdout

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_mermaid_directive_and_state_classes(self):
        for out in (self.empty_out, self.approved_out):
            first = out.lstrip().splitlines()[0]
            self.assertRegex(first, r"^(flowchart|graph|stateDiagram-v2)\b")
            self.assertIn("classDef", out)
            self.assertIn("-.->", out)
            self.assertIn("-->", out)

    def test_output_is_live_not_static(self):
        self.assertNotEqual(self.empty_out, self.approved_out)


class Graph009ExitCodeTests(unittest.TestCase):
    """0 any readable spec-dir; 1 unreadable (message, not a
    traceback); 2 usage errors."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph009-"))
        cls.spec_dir = spec_only(cls._tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_readable_dir_exits_zero(self):
        self.assertEqual(run_cli(self.spec_dir).returncode, 0)

    def test_missing_dir_exits_one_with_message(self):
        r = run_cli(self._tmp / "nope")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertNotIn("Traceback", r.stderr)

    def test_file_not_dir_exits_one(self):
        r = run_cli(self.spec_dir / "spec.md")
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)

    def test_usage_errors_exit_two(self):
        self.assertEqual(subprocess.run(
            [sys.executable, str(GRAPH)], capture_output=True).returncode, 2)
        self.assertEqual(run_cli(self.spec_dir, "--bogus").returncode, 2)
        self.assertEqual(run_cli(self.spec_dir, "--explain").returncode, 2)


class Graph010NonGitTests(unittest.TestCase):
    """Git-derived signals degrade loudly — a visible
    `SKIPPED (not a git repo)` line in the report and an explicit git field."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph010-"))
        cls.spec_dir = copy_fixture(cls._tmp)
        cls.report = run_cli(cls.spec_dir).stdout
        cls.state = compute(cls.spec_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_report_carries_the_git_line(self):
        self.assertIn("git: SKIPPED (not a git repo)", self.report)

    def test_json_git_field_encodes_unavailability(self):
        self.assertFalse(self.state["git"]["available"])
        self.assertIsNone(self.state["git"]["head"])

    def test_converge_loop_reports_skip(self):
        self.assertIn("SKIPPED", self.state["loops"]["converge"])
        self.assertIn("not a git repo", self.state["loops"]["converge"])


class Graph011ExplainTests(unittest.TestCase):
    """--explain matches the JSON reason; execute explains the
    per-task frontier; unknown nodes exit 2 listing the valid names."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph011-"))
        cls.spec_dir = spec_only(cls._tmp / "a")
        cls.approved = copy_fixture(cls._tmp / "b")
        set_status(cls.approved, "approved")
        write(cls.approved / "task.md", APPROVED_TASKS)
        cls.state = compute(cls.spec_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_explain_qa_matches_json_reason(self):
        r = run_cli(self.spec_dir, "--explain", "qa")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(self.state["nodes"]["qa"]["reason"], r.stdout)

    def test_explain_tech_names_the_research_requirement(self):
        r = run_cli(self.spec_dir, "--explain", "tech")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("research", r.stdout)

    def test_explain_execute_lists_per_task_readiness(self):
        r = run_cli(self.approved, "--explain", "execute")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("T001", r.stdout)
        self.assertIn("T002", r.stdout)
        self.assertIn("T003", r.stdout)
        self.assertIn("runnable", r.stdout)

    def test_unknown_node_exits_two_with_valid_names(self):
        r = run_cli(self.spec_dir, "--explain", "bogus")
        self.assertEqual(r.returncode, 2)
        for name in ("spec", "tech", "execute", "archive"):
            self.assertIn(name, r.stdout + r.stderr)


class Graph012VerifyTests(unittest.TestCase):
    """verify reflects check.py — blocked on a red docset with
    the failing checks named, done once the docset is consistent."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="graph012-"))
        self.spec_dir = copy_fixture(self._tmp)

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_green_fixture_verifies_done(self):
        self.assertEqual(compute(self.spec_dir)["nodes"]["verify"]["state"],
                         "done")

    def test_broken_docset_blocks_verify_with_reason(self):
        task = (self.spec_dir / "task.md").read_text(encoding="utf-8")
        broken = task.replace(
            "## Conventions",
            "- [ ] T009 (after T999) broken dependency (FR-001)\n\n"
            "## Conventions")
        write(self.spec_dir / "task.md", broken)
        n = compute(self.spec_dir)["nodes"]
        self.assertEqual(n["verify"]["state"], "blocked")
        self.assertIn("check.py", n["verify"]["reason"])

    def test_fixing_the_defect_restores_verify_done(self):
        self.test_broken_docset_blocks_verify_with_reason()  # build red state
        write(self.spec_dir / "task.md",
              (FIXTURE / "task.md").read_text(encoding="utf-8"))
        self.assertEqual(compute(self.spec_dir)["nodes"]["verify"]["state"],
                         "done")


class Graph013FixtureIntegrationTests(unittest.TestCase):
    """graph.py on the real mini-spec fixture — exit 0, coherent
    state, and byte-identical directory checksums before/after (no mutation)."""

    @classmethod
    def setUpClass(cls):
        cls.before = dir_checksum(FIXTURE)
        r = subprocess.run(
            [sys.executable, str(SCRIPTS / "graph.py"), str(FIXTURE),
             "--state-json"], capture_output=True, text=True, timeout=300)
        cls.rc = r.returncode
        cls.stdout = r.stdout
        cls.after = dir_checksum(FIXTURE)

    def test_exit_zero_valid_json_no_mutation(self):
        self.assertEqual(self.rc, 0)
        s = json.loads(self.stdout)
        self.assertEqual(self.before, self.after, "fixture was mutated")

    def test_coherent_state_for_the_check_green_fixture(self):
        n = json.loads(self.stdout)["nodes"]
        self.assertEqual(n["spec"]["state"], "done")
        self.assertEqual(n["research"]["state"], "SKIPPED")
        for name in ("tech", "plan", "qa", "tasks", "verify"):
            self.assertEqual(n[name]["state"], "done", name)
        self.assertEqual(n["approve"]["state"], "READY")
        self.assertEqual(n["execute"]["state"], "blocked")
        self.assertEqual(json.loads(self.stdout)["frontier"], ["approve"])


class Graph014EndStateTests(unittest.TestCase):
    """A done-status docset with every task ticked is complete —
    tick-commit reads the explicit non-git skip and archive is the frontier
    (no gate holds it); a zero-file dir reports spec pending/blocked,
    exit 0, no crash."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph014-"))
        cls.done_dir = done_fixture(cls._tmp / "a")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_done_spec_is_archive_ready(self):
        r = run_cli(self.done_dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("run archive.sh", r.stdout)
        self.assertNotIn("AWAITING HUMAN", r.stdout)

    def test_run_on_done_spec_reports_completion_without_spawns(self):
        r = run_cli(self.done_dir, "--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("workflow complete", r.stdout)
        self.assertNotIn("AWAITING HUMAN", r.stdout)
        self.assertFalse((self.done_dir / "spawns").exists(),
                         "no spawn at workflow completion")

    def test_zero_file_dir_is_pending_not_a_crash(self):
        empty = self._tmp / "b" / "specs" / "void"
        empty.mkdir(parents=True)
        r = run_cli(empty)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(compute(empty)["nodes"]["spec"]["state"], "blocked")


NOTE_LINE = "      done 2026-09-08 — proof: python3 -m pytest repo/test_calc.py green\n"


class Graph015TickCommitEvidenceTests(unittest.TestCase):
    """Tick evidence is durable task.md
    state — the specstate parser reads ticked/struck counts and the gaps
    (unticked, ticked-without-proof-note) the tick-commit gate consumes once
    execute is done. Node-level: a docset whose tasks all landed unticked
    sits directly at the tick-commit human gate, with the prove-and-tick
    need text naming the missing ticks."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="graph015-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)

    def test_landed_docset_sits_at_the_tick_commit_gate(self):
        d = implemented_fixture(self._tmp / "a")
        s = compute(d)
        n = s["nodes"]
        self.assertEqual(n["execute"]["state"], "done")
        self.assertEqual(n["tick-commit"]["state"], "READY")
        self.assertIn("HUMAN GATE", n["tick-commit"]["reason"])
        self.assertIn("prove green", n["tick-commit"]["reason"])
        self.assertIn("T001", n["tick-commit"]["reason"])
        self.assertEqual(n["archive"]["state"], "blocked")

    def test_tick_evidence_parser_reads_counts_and_gaps(self):
        open_ev = graph.specstate.tick_evidence(APPROVED_TASKS)
        self.assertEqual((open_ev.total, open_ev.ticked, open_ev.struck),
                         (3, 0, 0))
        self.assertEqual(open_ev.unticked, ["T001", "T002", "T003"])
        self.assertEqual(open_ev.noteless, [])
        done_ev = graph.specstate.tick_evidence(TICKED_ALL_TASKS)
        self.assertEqual((done_ev.total, done_ev.ticked, done_ev.struck),
                         (3, 3, 0))
        self.assertEqual(done_ev.unticked, [])
        self.assertEqual(done_ev.noteless, [])
        noteless_ev = graph.specstate.tick_evidence(
            TICKED_ALL_TASKS.replace(NOTE_LINE, "", 1))
        self.assertEqual(noteless_ev.unticked, [])
        self.assertEqual(noteless_ev.noteless, ["T001"])
        struck_ev = graph.specstate.tick_evidence(STRUCK_DEP_TASKS)
        self.assertEqual(struck_ev.struck, 1)
        self.assertNotIn(None, struck_ev.unticked)
        self.assertTrue(set(struck_ev.unticked) >= {"T002", "T003"})


MUTATING_TC = "touch proof-canary.txt"


def mutating_test_md(spec_dir: Path) -> None:
    """Swap the fixture's real pytest TC pass conditions for a mutating
    command — the probe no graph inspection mode may execute."""
    test = (FIXTURE / "test.md").read_text(encoding="utf-8")
    for tc in ("multiply", "zero"):
        test = test.replace(
            f"`cd repo && python3 -m pytest test_calc.py -k {tc}` exits 0",
            f"`{MUTATING_TC}` exits 0")
    write(spec_dir / "test.md", test)


class Graph016InertInspectionTests(unittest.TestCase):
    """Every inspection mode — report,
    --state-json, --mermaid, --explain, --emit-spawns, --run --dry-run —
    computes state without executing repository or test.md commands. A
    mutating pass condition stays inert end-to-end; compute_state reaches
    no proof probe."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="graph016-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)
        d = copy_fixture(self._tmp)
        set_status(d, "approved")
        write(d / "task.md", IMPLEMENTED_ALL_TASKS)
        mutating_test_md(d)
        self.spec_dir = d

    def assert_canary_absent(self):
        for root in (self._tmp, self.spec_dir):
            self.assertFalse((root / "proof-canary.txt").exists(),
                             "the mutating pass condition executed")

    def test_mutating_pass_condition_stays_inert_in_every_mode(self):
        modes = ([], ["--state-json"], ["--mermaid"],
                 ["--explain", "tick-commit"],
                 ["--emit-spawns"], ["--run", "--dry-run"])
        for argv in modes:
            r = run_cli(self.spec_dir, *argv)
            self.assertEqual(r.returncode, 0, (argv, r.stderr))
            self.assertNotIn("Traceback", r.stderr)
            self.assert_canary_absent()


DELIVERY_SHA = "feed7c0"


def with_delivery_record(tasks_md: str, record: str) -> str:
    """task.md text with the `Delivered:` header record appended — record is
    the line body, e.g. `commit @ feed7c0`, the non-git skip `commit @ -`,
    or the scaffold's pending placeholder wording."""
    return tasks_md + f"\n**Delivered**: {record}\n"


class Graph018DeliveryEvidenceTests(unittest.TestCase):
    """tick-commit's done citation carries
    durable evidence — the task.md tick counts with proof notes plus the
    delivery record: `Delivered: commit @ <sha>` where git exists, the
    explicit non-git skip where it does not. Ticks alone never read done in
    a git repo, a dash is not a SHA there, and the scaffold's pending
    placeholders never read as records."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="graph018-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)

    def compute_in_git(self, spec_dir):
        """compute_state with the git probes mocked as a real repository
        (never initialized)."""
        with unittest.mock.patch.object(graph.specstate, "git_available",
                                        return_value=True), \
             unittest.mock.patch.object(graph.specstate, "head_sha",
                                        return_value=DELIVERY_SHA), \
             unittest.mock.patch.object(graph, "run_check", return_value=0):
            return compute(spec_dir)

    def delivered(self, name, record):
        d = ticked_fixture(self._tmp / name)
        tasks = (d / "task.md").read_text(encoding="utf-8")
        write(d / "task.md", with_delivery_record(tasks, record))
        return d

    def test_recorded_commit_sha_reads_tick_commit_done(self):
        d = self.delivered("a", f"commit @ {DELIVERY_SHA}")
        n = self.compute_in_git(d)["nodes"]
        self.assertEqual(n["tick-commit"]["state"], "done")
        self.assertIn(f"Delivered: commit @ {DELIVERY_SHA}",
                      n["tick-commit"]["reason"])
        self.assertIn("recorded in task.md", n["tick-commit"]["reason"])
        self.assertNotIn("delivery unproven", n["tick-commit"]["reason"])

    def test_tiny_spec_reads_its_record_from_evidence_plain_or_bold(self):
        for name, line in (("t1", "Delivered: commit @ "), ("t2", "**Delivered**: commit @ ")):
            d = ticked_fixture(self._tmp / name)
            (d / "task.md").unlink()
            write(d / "spec.md", TINY_SPEC.replace("**Status**: draft", "**Status**: approved")
                  .replace("- [ ] T001", "- [x] T001")
                  .replace("  - Accept:", "  - done 2026-10-10 \u2014 green\n  - Accept:")
                  + f"{line}{DELIVERY_SHA}\n")
            n = self.compute_in_git(d)["nodes"]
            self.assertEqual(n["tick-commit"]["state"], "done", n["tick-commit"])
            self.assertIn("recorded in spec.md", n["tick-commit"]["reason"])

    def test_ticks_without_delivery_record_stay_ready(self):
        d = ticked_fixture(self._tmp / "b")
        n = self.compute_in_git(d)["nodes"]
        self.assertEqual(n["tick-commit"]["state"], "READY")
        self.assertIn("delivery unproven", n["tick-commit"]["reason"])
        self.assertIn("no commit SHA observed", n["tick-commit"]["reason"])

    def test_dash_skip_record_is_not_a_sha_where_git_exists(self):
        d = self.delivered("c", "commit @ -")
        n = self.compute_in_git(d)["nodes"]
        self.assertEqual(n["tick-commit"]["state"], "READY")
        self.assertIn("delivery unproven", n["tick-commit"]["reason"])

    def test_delivered_pending_placeholder_stays_ready(self):
        d = self.delivered(
            "d", "pending — the orchestrator writes `commit @ <sha>` here")
        n = self.compute_in_git(d)["nodes"]
        self.assertEqual(n["tick-commit"]["state"], "READY")
        self.assertIn("delivery unproven", n["tick-commit"]["reason"])

    def test_non_git_skip_record_keeps_done(self):
        d = self.delivered("e", "commit @ -")
        s = compute(d)
        self.assertEqual(s["git"]["available"], False)
        self.assertEqual(s["nodes"]["tick-commit"]["state"], "done")
        self.assertIn("SKIPPED (not a git repo)",
                      s["nodes"]["tick-commit"]["reason"])

    def test_done_status_without_delivery_record_still_pauses(self):
        # find_pause keys on the delivery record, not spec.md Status: a Status
        # hand-set to done before the Delivered record still pauses at tick-commit
        d = ticked_fixture(self._tmp / "f", status="done")
        with unittest.mock.patch.object(graph.specstate, "git_available",
                                        return_value=True), \
             unittest.mock.patch.object(graph.specstate, "head_sha",
                                        return_value=DELIVERY_SHA), \
             unittest.mock.patch.object(graph, "run_check", return_value=0):
            pause = graph.find_pause(compute(d))
        self.assertIsNotNone(pause)
        self.assertEqual(pause[0], "tick-commit")

    def test_scaffold_placeholder_reads_pending_never_done(self):
        d = scaffold(self._tmp / "t")
        tasks = (d / "task.md").read_text(encoding="utf-8")
        self.assertEqual(graph.specstate.delivery_state(tasks),
                         ("pending", None))


# ---------------------------------------------------------------------------
# Executor modes (--emit-spawns / --run). Payloads are built
# from doc state alone (brief bodies + protocol/shared-protocol.md + filled
# input payload) into specs/<name>/spawns/wave-<N>/; --run loops waves with the
# configured runner and pauses AWAITING HUMAN at every judgment node without
# ever mutating doc state. The default runner is `print` (echo only).
# ---------------------------------------------------------------------------

def doc_hashes(spec_dir: Path) -> dict:
    """Content hashes of the doc files directly in the spec dir — the doc
    state whose invariance the executor guarantees (spawns/ excluded)."""
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(spec_dir.glob("*.md"))}


def grounding_fixture(tmp: Path, name: str = "demo") -> Path:
    """Spec + real research: tech ∥ qa both READY (the grounding wave)."""
    d = scaffold(tmp, name)
    write(d / "spec.md", (FIXTURE / "spec.md").read_text(encoding="utf-8"))
    write_research(d)
    return d


def approved_fixture(tmp: Path, name: str = "demo") -> Path:
    """Approved + three crafted tasks: execute is the whole frontier
    (T001 runnable, T002 dep-chained, T003 at cap)."""
    d = copy_fixture(tmp, name)
    set_status(d, "approved")
    write(d / "task.md", APPROVED_TASKS)
    return d


FIX_ROUND_TASKS = """# Tasks: demo

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)
Status reflects code state per [tech-spec.md](tech-spec.md) § Code state, not intent.

## Burndown
| Phase | Total | Done | Verified |
|-------|-------|------|----------|
| 1     | 1     | 0 |          |
| **Σ** | 1     | 0 |          |

## Phase 1: land the feature (FR-001, FR-002)
- [ ] T001 (fix 2/5) rescue the stalled refactor (FR-001, FR-002)
  - fix 1 — E   AssertionError: multiply(2, 3) returned 5
  - fixed 1 — clamp factors in repo/calc.py — pytest -k multiply green
  - fix 2 — TypeError: multiply() got an unexpected keyword argument

## Conventions
- `- [ ]` todo · `(in-progress)` claimed · `- [x]` done + proof note
"""


def fix_round_fixture(tmp: Path, name: str = "demo") -> Path:
    """Approved + one task reopened at fix round 2: round 1's open and
    closed sub-lines on the entry, its evidence in notes/T001.md."""
    d = approved_fixture(tmp, name)
    write(d / "task.md", FIX_ROUND_TASKS)
    (d / "notes").mkdir()
    write(d / "notes" / "T001.md",
          "## Fix round 1\n$ pytest -k multiply\n"
          "E   AssertionError: multiply(2, 3) returned 5\n")
    return d


TICKED_ALL_TASKS = """# Tasks: demo

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)
Status reflects code state per [tech-spec.md](tech-spec.md) § Code state, not intent.

## Burndown
| Phase | Total | Done | Verified |
|-------|-------|------|----------|
| 1     | 3     | 3 |          |
| **Σ** | 3     | 3 |          |

## Phase 1: land the feature (FR-001, FR-002)
- [x] T001 [P] implement multiply in `repo/calc.py` (FR-001)
      done 2026-09-08 — proof: python3 -m pytest repo/test_calc.py green
- [x] T002 (after T001) wire the caller `repo/test_calc.py` (FR-001)
      done 2026-09-08 — proof: python3 -m pytest repo/test_calc.py green
- [x] T003 (fix 5/5) rescue the stalled refactor (FR-002)
      done 2026-09-08 — proof: python3 -m pytest repo/test_calc.py green

## Conventions
- `- [ ]` todo · `(in-progress)` claimed · `- [x]` done + proof note
"""


def ticked_fixture(tmp: Path, name: str = "demo",
                   status: str = "approved") -> Path:
    """All tasks ticked with their proof notes at the given lifecycle
    status: the tick-commit stretch of the graph (execute done; the gate
    reads the tick evidence plus the delivery record)."""
    d = copy_fixture(tmp, name)
    set_status(d, status)
    write(d / "task.md", TICKED_ALL_TASKS)
    return d


def implemented_fixture(tmp: Path, name: str = "demo") -> Path:
    """All tasks `(implemented)`, none ticked: execute's completion state
    without any tick — the delivery-pending
    stretch where tick-commit is the pending human gate."""
    d = copy_fixture(tmp, name)
    set_status(d, "approved")
    write(d / "task.md", IMPLEMENTED_ALL_TASKS)
    return d


class Exec001EmitSpawnsTests(unittest.TestCase):
    """--emit-spawns writes one self-contained payload per
    frontier agent node under spawns/wave-<N>/ — brief body (frontmatter
    stripped) contiguous + byte-verbatim, protocol/shared-protocol.md verbatim,
    filled input payload naming spec dir + FR list, resolved skill_dir."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="exec001-"))
        cls.spec_dir = grounding_fixture(cls._tmp)
        cls.r = run_cli(cls.spec_dir, "--emit-spawns")
        cls.wave = cls.spec_dir / "spawns" / "wave-1"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_one_payload_per_frontier_agent_in_the_grounding_wave(self):
        self.assertEqual(self.r.returncode, 0, self.r.stderr)
        self.assertEqual(sorted(p.name for p in self.wave.glob("*.md")),
                         ["qa.md", "tech.md"])
        self.assertIn("wave-1", self.r.stdout)

    def test_brief_body_is_contiguous_verbatim_frontmatter_stripped(self):
        for name, brief in (("tech.md", "architect.md"),
                            ("qa.md", "tester.md")):
            raw = (SKILL / "agents" / brief).read_text(encoding="utf-8")
            _, frontmatter, body = raw.split("---\n", 2)
            payload = (self.wave / name).read_text(encoding="utf-8")
            self.assertIn(body.strip(), payload, name)
            self.assertNotIn(frontmatter, payload, name)

    def test_shared_protocol_verbatim_for_every_role(self):
        protocol = (SKILL / "protocol" / "shared-protocol.md").read_text(
            encoding="utf-8")
        for name in ("tech.md", "qa.md"):
            payload = (self.wave / name).read_text(encoding="utf-8")
            self.assertIn(protocol, payload, name)

    def test_wave_dir_override(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec001b-"))
        try:
            d = grounding_fixture(tmp)
            out = tmp / "custom-wave"
            r = run_cli(d, "--emit-spawns", "--wave-dir", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(sorted(p.name for p in out.glob("*.md")),
                             ["qa.md", "tech.md"])
            self.assertFalse((d / "spawns").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_a_wave_emit_replaces_the_kits_earlier_payloads(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec001c-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        d = grounding_fixture(tmp)
        wave = d / "spawns" / "wave-1"
        wave.mkdir(parents=True)
        for stale in ("implementer.md", "implementer-T001.md",
                      "planner.md", "reviewer-diff.patch"):
            write(wave / stale, "left by an earlier emit\n")
        write(wave / "notes.txt", "not the kit's file\n")
        self.assertEqual(run_cli(d, "--emit-spawns").returncode, 0)
        self.assertEqual(sorted(p.name for p in wave.iterdir()),
                         ["notes.txt", "qa.md", "tech.md"])
        # a repair emit adds its one file beside a wave that may be in flight
        self.assertEqual(
            run_cli(d, "--emit-spawns", "--repair", "plan").returncode, 0)
        self.assertEqual(
            sorted(p.name for p in wave.glob("*.md")),
            ["planner.md", "qa.md", "tech.md"])

    def test_input_payload_names_spec_dir_frs_and_skill_dir(self):
        payload = (self.wave / "tech.md").read_text(encoding="utf-8")
        self.assertIn(str(self.spec_dir), payload)
        self.assertIn("**FR-001**", payload)
        self.assertIn(str(SKILL), payload)


class Exec002SpawnsDerivedOnlyTests(unittest.TestCase):
    """spawns/ is a derived, regenerate-only artifact — check.py's
    output and exit are identical with and without it, and re-emitting after
    deletion regenerates byte-identical payloads."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec002-"))
        self.spec_dir = grounding_fixture(self._tmp)
        run_cli(self.spec_dir, "--emit-spawns")

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def check_run(self):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "check.py"), str(self.spec_dir)],
            capture_output=True, text=True, timeout=300)

    def test_check_output_identical_with_and_without_spawns(self):
        with_spawns = self.check_run()
        shutil.rmtree(self.spec_dir / "spawns")
        without = self.check_run()
        self.assertEqual(with_spawns.returncode, without.returncode)
        self.assertEqual(with_spawns.stdout, without.stdout)

    def test_reemit_regenerates_identical_payloads(self):
        before = {p.name: p.read_bytes()
                  for p in (self.spec_dir / "spawns").rglob("*.md")}
        shutil.rmtree(self.spec_dir / "spawns")
        r = run_cli(self.spec_dir, "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stderr)
        after = {p.name: p.read_bytes()
                 for p in (self.spec_dir / "spawns").rglob("*.md")}
        self.assertEqual(before, after)
        tmp = Path(tempfile.mkdtemp(prefix="exec002fix-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        fix = fix_round_fixture(tmp)
        # this skill ships no developer brief: the execute payload pins at
        # the shared builder, byte-identical across skills via parity
        entry = graph.specstate.task_entries(
            (fix / "task.md").read_text(encoding="utf-8"))[0]
        payload = graph.input_payload_for(
            "execute", fix, fix.parent.parent, entry)
        self.assertIn("round history (the entry's fix/fixed note lines, "
                      "verbatim):", payload)
        self.assertIn("- fix 1 — E   AssertionError: multiply(2, 3) "
                      "returned 5", payload)
        self.assertIn("- fixed 1 — clamp factors in repo/calc.py — pytest "
                      "-k multiply green", payload)
        self.assertIn("- fix 2 — TypeError: multiply() got an unexpected "
                      "keyword argument", payload)
        self.assertIn("failure evidence and prior attempts", payload)
        # the payload states the rounds' arithmetic, and from the second
        # round on points at the rule the round history is read with
        self.assertIn("- Fix round 2 — failure evidence and prior attempts",
                      payload)
        self.assertIn("- Rounds: four rounds spawn, the fifth failure stops "
                      "— this is round 2", payload)
        self.assertIn("- Same-signature rule: when the newest `## Fix "
                      "round` section's `$ <command>` line is the same "
                      "command as the round before it", payload)

    def test_task_md_never_mentions_spawns(self):
        self.assertNotIn(
            "spawns",
            (self.spec_dir / "task.md").read_text(encoding="utf-8"))


class Exec003DryRunTests(unittest.TestCase):
    """--run --dry-run prints the full wave plan (frontier, payload
    paths, runner invocations) and changes nothing but the payload files."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="exec003-"))
        cls.spec_dir = approved_fixture(cls._tmp)
        cls.before = doc_hashes(cls.spec_dir)
        cls.r = run_cli(cls.spec_dir, "--run", "--dry-run")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_doc_state_unchanged_modulo_spawns(self):
        self.assertEqual(self.before, doc_hashes(self.spec_dir))


class Exec004GatePauseTests(unittest.TestCase):
    """--run pauses AWAITING HUMAN on judgment nodes — an
    undetermined research-gate stops before any wave; a draft-spec approve
    gate stops without ever writing Status."""

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_undetermined_gate_pauses_before_any_spawn(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec004a-"))
        d = spec_only(self._tmp)
        r = run_cli(d, "--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        # the research gate is the orchestrator's judgment, never the user's
        self.assertIn("AWAITING ORCHESTRATOR: research-gate", r.stdout)
        self.assertNotIn("AWAITING HUMAN", r.stdout)
        self.assertFalse((d / "spawns").exists(), "no wave for a gate")

    def test_approve_gate_pauses_and_never_writes_status(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec004b-"))
        d = copy_fixture(self._tmp)  # draft, verify green with crafted tasks
        write(d / "task.md", APPROVED_TASKS)
        before = doc_hashes(d)
        r = run_cli(d, "--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("AWAITING HUMAN: approve", r.stdout)
        self.assertEqual(before, doc_hashes(d))


class Exec005GateHashInvarianceTests(unittest.TestCase):
    """At every human gate --run stops with AWAITING HUMAN and
    mutates no doc state — no Status writes, no ticks, no marker removals."""

    def run_gate(self, spec_dir):
        before = doc_hashes(spec_dir)
        r = run_cli(spec_dir, "--run")
        return r, before, doc_hashes(spec_dir)

    def test_clarify_gate_holds_and_never_edits_spec(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec005a-"))
        try:
            d = spec_only(tmp)
            spec = (FIXTURE / "spec.md").read_text(encoding="utf-8")
            write(d / "spec.md",
                  spec + "\nNEEDS CLARIFICATION: how should X behave?\n")
            r, before, after = self.run_gate(d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("AWAITING HUMAN: clarify", r.stdout)
            self.assertEqual(before, after)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_tick_commit_gate_holds_and_never_edits_docs(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec005b-"))
        try:
            d = implemented_fixture(tmp)  # execute done, the tick pending
            r, before, after = self.run_gate(d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("AWAITING HUMAN: tick-commit", r.stdout)
            self.assertEqual(before, after)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_no_gate_fixture_ever_gets_ticked_by_run(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec005e-"))
        try:
            d = approved_fixture(tmp)
            r, before, after = self.run_gate(d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(before, after)
            self.assertNotIn("- [x] T0",
                             (d / "task.md").read_text(encoding="utf-8"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Exec006RunnerTemplateTests(unittest.TestCase):
    """--runner placeholders are substituted verbatim with real
    paths; no unsubstituted {...} token survives in the echoed lines.
    {model} takes each payload's brief model."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="exec006-"))
        cls.spec_dir = grounding_fixture(cls._tmp)
        cls.r = run_cli(
            cls.spec_dir, "--run", "--dry-run", "--runner",
            "agentx spawn --prompt {prompt_file} --as {role} "
            "--cwd {spec_dir} --skill {skill_dir} --model {model}")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def runner_lines(self):
        return [ln for ln in self.r.stdout.splitlines() if "agentx" in ln]

    def test_two_substituted_invocations(self):
        self.assertEqual(self.r.returncode, 0, self.r.stderr)
        self.assertEqual(len(self.runner_lines()), 2)

    def test_no_residual_placeholders(self):
        for ln in self.runner_lines():
            self.assertNotIn("{", ln, ln)

    def test_each_placeholder_gets_a_real_value(self):
        lines = self.runner_lines()
        for role, payload in (("tech", "tech.md"), ("qa", "qa.md")):
            ln = next(l for l in lines if f"--as {role}" in l)
            self.assertIn(str(self.spec_dir / "spawns" / "wave-1" / payload), ln)
            self.assertIn(f"--cwd {self.spec_dir}", ln)
            self.assertIn(f"--skill {SKILL}", ln)
            # neither brief pins a model: the harness's own is inherited
            self.assertTrue(ln.endswith("--model inherit"), ln)


class Exec007MaxWavesTests(unittest.TestCase):
    """--max-waves bounds the loop — exactly one wave with the
    bound at 1 (print runner: doc state untouched); a runner that really
    writes artifacts advances the frontier and the bound still holds."""

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_bound_of_one_with_print_runner_changes_nothing(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec007a-"))
        d = grounding_fixture(self._tmp)
        before = doc_hashes(d)
        r = run_cli(d, "--run", "--max-waves", "1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("== wave"), 1)
        self.assertIn("max-waves", r.stdout)
        self.assertEqual(before, doc_hashes(d),
                         "the print runner never advances doc state")

    def test_print_runner_stops_after_one_wave_naming_the_agent_types(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec007c-"))
        d = grounding_fixture(self._tmp)
        r = run_cli(d, "--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("== wave"), 1)
        self.assertIn("wave emitted — spawn these payloads", r.stdout)
        self.assertIn("at most 5 per message (1 message(s);", r.stdout)
        self.assertIn("then re-run after the last message", r.stdout)
        self.assertNotIn("no doc-state change", r.stdout)
        self.assertIn("(role: tech, node: tech) — agent type "
                      "spec-architect", r.stdout)
        self.assertIn("(role: qa, node: qa) — agent type spec-tester", r.stdout)

    def progress_runner(self, spec_dir: Path) -> str:
        map_py = ("import shutil,sys;r,s=sys.argv[1],sys.argv[2];"
                  "m={'planner':'plan.md','tech':'tech-spec.md',"
                  "'qa':'test.md','task-breaker':'task.md'};"
                  "shutil.copy(s+'-seed-'+r+'.md', s+'/'+m[r])")
        return f'python3 -c "{map_py}" {{role}} {{spec_dir}}'

    def seed(self, spec_dir: Path, role: str, text: str) -> None:
        write(Path(f"{spec_dir}-seed-{role}.md"), text)

    def test_real_runner_progresses_and_bound_holds_at_one(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec007b-"))
        d = grounding_fixture(self._tmp)
        self.seed(d, "planner",
                  "# Plan: demo\n\n## Milestone 1: multiply lands\n"
                  "All FR-001 and FR-002 work lands here; checkpoint: pytest "
                  "green.\n\n## Parallelization map\n- planner area: "
                  "`repo/calc.py` disjoint from `repo/test_calc.py`\n")
        self.seed(d, "tech",
                  "# Tech spec: demo\n\n" + GROUNDED_BODY +
                  "## Approach\nA plain function in the "
                  "arithmetic module (FR-001).\n\n### D-001: plain function\n"
                  "Context: small module. Decision: plain function. "
                  "Consequences: none.\n\n" + SKIP_SECTION_BODY)
        self.seed(d, "qa",
                  "# Test cases: demo\n\n## TC-001 — multiply\n"
                  "- **Traces to**: FR-001\n"
                  "- **Pass condition**: `python3 -c 'print(42)'` exits 0\n")
        plan_before = (d / "plan.md").read_bytes()
        task_before = (d / "task.md").read_bytes()
        r = run_cli(d, "--run", "--max-waves", "1",
                    "--runner", self.progress_runner(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("== wave"), 1)
        self.assertIn("max-waves", r.stdout)
        self.assertIn("## Code state", (d / "tech-spec.md").read_text(
            encoding="utf-8"), "runner really ran")
        self.assertIn("TC-001", (d / "test.md").read_text(encoding="utf-8"))
        self.assertEqual((d / "plan.md").read_bytes(), plan_before,
                         "wave 2 never ran (plan waits on tech)")
        self.assertEqual((d / "task.md").read_bytes(), task_before)

    def test_max_waves_three_reaches_the_task_list(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec007c-"))
        d = grounding_fixture(self._tmp)
        self.seed(d, "planner",
                  "# Plan: demo\n\n## Milestone 1: multiply lands\n"
                  "All FR-001 and FR-002 work lands here; checkpoint: pytest "
                  "green.\n\n## Parallelization map\n- planner area: "
                  "`repo/calc.py` disjoint from `repo/test_calc.py`\n")
        self.seed(d, "tech",
                  "# Tech spec: demo\n\n" + GROUNDED_BODY +
                  "## Approach\nA plain function in the "
                  "arithmetic module (FR-001).\n\n### D-001: plain function\n"
                  "Context: small module. Decision: plain function. "
                  "Consequences: none.\n\n" + SKIP_SECTION_BODY)
        self.seed(d, "qa",
                  "# Test cases: demo\n\n## TC-001 — multiply\n"
                  "- **Traces to**: FR-001\n"
                  "- **Pass condition**: `python3 -c 'print(42)'` exits 0\n")
        task_seed = (
            "# Tasks: demo\n\n"
            "## Burndown\n| Phase | Total | Done | Verified |\n"
            "|-------|-------|------|----------|\n"
            "| 1     | 1     | 0    |          |\n"
            "| **Σ** | 1     | 0    |          |"
            "\n\n## Phase 1: multiply (FR-001)\n"
            "- [ ] T001 implement multiply in `repo/calc.py` (FR-001)\n")
        self.seed(d, "task-breaker", task_seed)
        r = run_cli(d, "--run", "--max-waves", "3",
                    "--runner", self.progress_runner(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("== wave"), 3)
        self.assertIn("max-waves", r.stdout)
        self.assertEqual((d / "task.md").read_text(encoding="utf-8"),
                         task_seed, "wave 3 ran the task-breaker payload")


class Exec008VerifyInRunTests(unittest.TestCase):
    """The mechanical verify node runs check.py directly inside
    --run (output/exit in the run log); a red check never advances."""

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_green_verify_logs_check_exit_zero(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec008a-"))
        d = copy_fixture(self._tmp)
        r = run_cli(d, "--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("check.py", r.stdout)
        self.assertIn("exit 0", r.stdout)
        self.assertIn("AWAITING HUMAN: approve", r.stdout)

    def test_red_verify_surfaces_failure_and_holds(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec008b-"))
        d = copy_fixture(self._tmp)
        task = (d / "task.md").read_text(encoding="utf-8")
        write(d / "task.md", task.replace(
            "## Conventions",
            "- [ ] T009 (after T999) broken dependency (FR-001)\n\n"
            "## Conventions"))
        before = doc_hashes(d)
        r = run_cli(d, "--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("exit 1", r.stdout)
        self.assertIn("FAIL", r.stdout)
        self.assertNotIn("AWAITING HUMAN", r.stdout)
        self.assertEqual(before, doc_hashes(d))


class Exec009PayloadBuildingTests(unittest.TestCase):
    """Implementer payloads carry the task entry byte-verbatim plus
    the TC acceptance commands; the researcher payload carries the
    questions recorded in tech-spec.md § Questions & options (emitted by
    --repair research once the run decision wrote them there)."""

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_researcher_payload_carries_research_questions(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec009b-"))
        d = spec_only(self._tmp)
        write(d / "tech-spec.md",
              "# Tech Spec: demo\n\n## Questions & options\n\n"
              "### Questions\n"
              "- Which integer overflow convention should multiply follow?\n"
              "- Should the operation accept bool operands (int subclass)?\n\n"
              "### Options summary\n"
              "- wrap or saturate — candidates: unbounded vs clamped\n")
        r = run_cli(d, "--emit-spawns", "--repair", "research")
        self.assertEqual(r.returncode, 0, r.stderr)
        payload = next((d / "spawns").rglob("researcher.md")).read_text(
            encoding="utf-8")
        self.assertIn("Which integer overflow convention should multiply "
                      "follow?", payload)
        self.assertIn("Should the operation accept bool operands", payload)
        self.assertIn("recorded in tech-spec.md § Questions & options", payload)
        self.assertIn("**FR-001**", payload)


class ConstitutionCitationTests(unittest.TestCase):
    """Agents are pointed at specs/CONSTITUTION.md only once it is
    filled — the template's example articles are not rules."""

    def test_an_unfilled_constitution_is_never_cited_as_constraints(self):
        tmp = Path(tempfile.mkdtemp(prefix="constitution-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        d = grounding_fixture(tmp)
        constitution = tmp / "specs" / "CONSTITUTION.md"
        cited = f"specs/CONSTITUTION.md at {constitution}"
        self.assertNotIn(cited, graph.input_payload_for("tech", d, tmp, None))
        review = graph.input_payload_for("approve", d, tmp, None)
        self.assertIn("never apply its placeholder articles", review)
        write(constitution, (FIXTURE.parent / "CONSTITUTION.md").read_text(
            encoding="utf-8"))
        self.assertIn(cited, graph.input_payload_for("tech", d, tmp, None))
        self.assertNotIn("placeholder articles",
                         graph.input_payload_for("approve", d, tmp, None))


class Exec010CrossModeNamingTests(unittest.TestCase):
    """--emit-spawns and --run --dry-run use identical payload
    paths under the same spawns/wave-<N>/ directory for the same state."""

    def test_identical_wave_paths_across_modes(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec010-"))
        try:
            d1 = grounding_fixture(tmp / "a")
            run_cli(d1, "--emit-spawns")
            emitted = sorted(str(p.relative_to(d1))
                             for p in (d1 / "spawns").rglob("*.md"))
            d2 = grounding_fixture(tmp / "b")
            r = run_cli(d2, "--run", "--dry-run")
            self.assertEqual(r.returncode, 0, r.stderr)
            planned = sorted(str(p.relative_to(d2))
                             for p in (d2 / "spawns").rglob("*.md"))
            self.assertEqual(emitted, planned)
            for rel in planned:
                self.assertIn(rel, r.stdout.replace("\\", "/"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class RunWaveDirTests(unittest.TestCase):
    """--wave-dir is honored by --run too —
    payloads land in DIR instead of the default spawns/wave-<N>/, the same
    override semantics --emit-spawns --wave-dir already has, and the
    runner sees the overridden path."""

    def run_wave(self, tmp: Path) -> tuple[Path, Path, subprocess.CompletedProcess]:
        d = grounding_fixture(tmp)
        out = tmp / "custom-wave"
        r = run_cli(d, "--run", "--max-waves", "1", "--wave-dir", str(out))
        return d, out, r

    def test_run_writes_payloads_into_wave_dir(self):
        tmp = Path(tempfile.mkdtemp(prefix="execrundir-"))
        try:
            d, out, r = self.run_wave(tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(sorted(p.name for p in out.glob("*.md")),
                             ["qa.md", "tech.md"])
            self.assertFalse((d / "spawns").exists(),
                             "--wave-dir must override the default location")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_runner_sees_the_overridden_payload_path(self):
        tmp = Path(tempfile.mkdtemp(prefix="execrundir2-"))
        try:
            _d, out, r = self.run_wave(tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn(str(out / "tech.md"),
                          r.stdout.replace("\\", "/"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Exec011RepairDeltaTests(unittest.TestCase):
    """--repair emits one non-frontier agent node's payload
    (the single-agent repair-run instrument), and a stale tech-spec
    Baseline scopes the tech payload to a DELTA RE-GROUND block — the
    files git says changed since the baseline, so the converge re-ground
    merges § Code state instead of rebuilding it. Degradations stay loud: no git, a
    fresh baseline, or a failing diff never reads as an empty delta."""

    def payload_for(self, tmp: Path, git=True, head="def5678",
                    diff=("repo/calc.py", "repo/test_calc.py"), prep=None):
        d = copy_fixture(tmp)
        if prep:
            prep(d)
        patches = [
            unittest.mock.patch.object(graph.specstate, "git_available",
                                       lambda repo: git),
            unittest.mock.patch.object(graph.specstate, "head_sha",
                                       lambda repo: head),
            unittest.mock.patch.object(graph.specstate, "diff_paths",
                                       lambda repo, b, h:
                                       list(diff) if diff is not None else None),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        return d, graph.input_payload_for(
            "tech", d, tmp / "repo", None)

    def test_stale_baseline_carries_delta_block(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec011a-"))
        try:
            _d, payload = self.payload_for(tmp)
            # copy_fixture's tech-spec Baseline is "mini-calc v1 @ 3fa9c21"
            self.assertIn("baseline: mini-calc v1 @ 3fa9c21", payload)
            self.assertIn("DELTA RE-GROUND: baseline 3fa9c21 != HEAD "
                          "def5678", payload)
            self.assertIn("do NOT rebuild", payload)
            self.assertIn("repo/calc.py", payload)
            self.assertIn("repo/test_calc.py", payload)
            # a later grounding re-grounds from the delta, never from intent
            self.assertNotIn("INTENT SEED", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_first_grounding_seeds_from_a_baselined_intent(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec011g-"))
        try:
            def first_grounding_after_intake(d):
                tech = (d / "tech-spec.md").read_text(encoding="utf-8")
                (d / "tech-spec.md").write_text(
                    tech.replace("**Baseline**: mini-calc v1 @ 3fa9c21",
                                 "**Baseline**: <version @ commit>"),
                    encoding="utf-8")
                (d / "intent.md").write_text(
                    "# Intent: mini\n\n**Baseline**: mini-calc v1 @ 3fa9c21\n",
                    encoding="utf-8")
            _d, payload = self.payload_for(
                tmp, prep=first_grounding_after_intake)
            self.assertIn("baseline: none recorded yet (first grounding)",
                          payload)
            self.assertIn("INTENT SEED", payload)
            self.assertIn("probed at 3fa9c21 (HEAD def5678)", payload)
            self.assertIn("repo/calc.py", payload)
            self.assertIn("never statuses", payload)
            self.assertNotIn("DELTA RE-GROUND", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_first_grounding_without_an_intent_baseline_has_no_seed(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec011h-"))
        try:
            def no_intake_evidence(d):
                tech = (d / "tech-spec.md").read_text(encoding="utf-8")
                (d / "tech-spec.md").write_text(
                    tech.replace("**Baseline**: mini-calc v1 @ 3fa9c21",
                                 "**Baseline**: <version @ commit>"),
                    encoding="utf-8")
                (d / "intent.md").unlink(missing_ok=True)
            _d, payload = self.payload_for(tmp, prep=no_intake_evidence)
            self.assertIn("baseline: none recorded yet (first grounding)",
                          payload)
            self.assertNotIn("INTENT SEED", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_fresh_baseline_has_no_delta_block(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec011b-"))
        try:
            _d, payload = self.payload_for(tmp, head="3fa9c21")
            self.assertNotIn("DELTA RE-GROUND", payload)
            self.assertNotIn("INTENT SEED", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_no_git_has_no_delta_block(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec011c-"))
        try:
            _d, payload = self.payload_for(tmp, git=False)
            self.assertNotIn("DELTA RE-GROUND", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_failing_diff_degrades_to_explicit_full_reground(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec011d-"))
        try:
            _d, payload = self.payload_for(tmp, diff=None)
            self.assertIn("delta: unavailable", payload)
            self.assertIn("re-ground § Code state in full", payload)
            self.assertNotIn("do NOT rebuild", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_empty_diff_says_refresh_the_stamp_only(self):
        tmp = Path(tempfile.mkdtemp(prefix="exec011e-"))
        try:
            _d, payload = self.payload_for(tmp, diff=())
            self.assertIn("no files changed", payload)
            self.assertIn("refresh", payload)
            self.assertNotIn("do NOT rebuild", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_repair_emits_the_named_node_alone(self):
        """The green fixture sits at the approve gate — --repair tech
        writes the tech payload and nothing of the frontier wave; the
        non-git tmp gets the plain full-grounding shape."""
        tmp = Path(tempfile.mkdtemp(prefix="exec011f-"))
        try:
            d = copy_fixture(tmp)
            r = run_cli(d, "--emit-spawns", "--repair", "tech")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(sorted(p.name for p in
                                    (d / "spawns").rglob("*.md")),
                             ["tech.md"])
            payload = next((d / "spawns").rglob("tech.md")).read_text(
                encoding="utf-8")
            self.assertIn("baseline: mini-calc v1 @ 3fa9c21", payload)
            self.assertNotIn("- DELTA RE-GROUND:", payload)  # non-git tmp
            self.assertIn("emitted 1 payload(s)", r.stdout)
            self.assertIn("repair: tech — single-node emit", r.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_docs_only_delta_excludes_the_specs_tree(self):
        """A commit touching only specs/ (task ticks, tech-spec.md's own
        refresh) can't invalidate a code citation — the delta filters
        the specs tree and reads 'no code files changed', never a
        forced re-ground (the cost this block exists to save)."""
        tmp = Path(tempfile.mkdtemp(prefix="exec011h-"))
        try:
            repo = tmp / "repo"
            d = repo / "specs" / "demo"
            d.mkdir(parents=True)
            write(d / "tech-spec.md",
                  "# Tech Spec: demo\n\n**Created**: 2026-09-13\n"
                  "**Baseline**: v1 @ 3fa9c21\n")
            for fn, f in (
                ("git_available", lambda repo: True),
                ("head_sha", lambda repo: "def5678"),
                ("diff_paths", lambda repo, b, h: [
                    "specs/CONSTITUTION.md", "specs/demo/tech-spec.md",
                    "specs/demo/task.md"]),
            ):
                p = unittest.mock.patch.object(graph.specstate, fn, f)
                p.start()
                self.addCleanup(p.stop)
            payload = graph.input_payload_for("tech", d, repo, None)
            self.assertIn("no code files changed", payload)
            self.assertIn("only the kit's doc trees", payload)
            self.assertNotIn("do NOT rebuild", payload)
            self.assertNotIn("specs/demo/task.md", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_repair_research_emits_the_researcher_alone(self):
        # the undetermined gate's run decision needs one payload, not the
        # frontier wave riding along with it
        tmp = Path(tempfile.mkdtemp(prefix="exec011g-"))
        try:
            d = spec_only(tmp)  # qa READY, research-gate undetermined
            r = run_cli(d, "--emit-spawns", "--repair", "research")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(
                sorted(p.name for p in (d / "spawns" / "wave-1")
                       .glob("*.md")),
                ["researcher.md"])
            self.assertIn("agent type spec-analyst", r.stdout)

            # a repair wave stays single-payload even where the frontier
            # would emit a fix-round implementer payload
            fix = fix_round_fixture(tmp / "fixround")
            r = run_cli(fix, "--emit-spawns", "--repair", "tech")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(
                sorted(p.name for p in (fix / "spawns").rglob("*.md")),
                ["tech.md"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_repair_approve_re_emits_the_contract_review(self):
        # re-approving a corrected spec needs a fresh review, but approve
        # is no longer the frontier once Status has moved past draft
        tmp = Path(tempfile.mkdtemp(prefix="exec011j-"))
        try:
            d = approved_fixture(tmp)
            r = run_cli(d, "--emit-spawns", "--repair", "approve")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(
                sorted(p.name for p in (d / "spawns").rglob("*.md")),
                ["reviewer-contract.md"])
            payload = next((d / "spawns").rglob("*.md")).read_text(
                encoding="utf-8")
            self.assertIn(
                f"Docset fingerprint: {graph.freeze.docset_fingerprint(d)}",
                payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_repair_constitution_emits_the_analysts_proposal_lens(self):
        # not a graph node: the constitution step's on-demand instrument
        tmp = Path(tempfile.mkdtemp(prefix="exec011k-"))
        try:
            d = spec_only(tmp)
            r = run_cli(d, "--emit-spawns", "--repair", "constitution")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("agent type spec-analyst", r.stdout)
            payload = (d / "spawns" / "wave-1" / "constitution.md"
                       ).read_text(encoding="utf-8")
            self.assertIn("## Carried lens — constitution ", payload)
            self.assertIn("**Writes**: nothing", payload)
            self.assertIn(f"- specs/CONSTITUTION.md: "
                          f"{d.parent / 'CONSTITUTION.md'}", payload)
            self.assertNotIn("Requirement list", payload)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_repair_refuses_a_node_whose_lens_this_package_lacks(self):
        # the intent lens ships with spec-define only
        tmp = Path(tempfile.mkdtemp(prefix="exec011i-"))
        try:
            d = spec_only(tmp)
            r = run_cli(d, "--emit-spawns", "--repair", "intent")
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("does not ship the intent lens", r.stderr)
            self.assertIn("/spec-define", r.stderr)
            self.assertFalse((d / "spawns").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Exec012RunnerFailureTests(unittest.TestCase):
    """A runner that exits nonzero or raises stops
    the run — the diagnostic names the role and node, graph.py exits
    RUNNER_FAILED_EXIT (3), and neither the wave's remaining payloads nor
    any later wave start. dry-run and the print runner never invoke
    anything, so they can never trip the failure path."""

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_nonzero_runner_exits_three_and_stops_everything(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec012a-"))
        d = grounding_fixture(self._tmp)  # wave 1: tech ∥ qa
        r = run_cli(d, "--run", "--runner", "exit 7")
        self.assertEqual(r.returncode, graph.RUNNER_FAILED_EXIT, r.stderr)
        self.assertEqual(r.stdout.count("== wave"), 1, "no later wave")
        self.assertEqual(r.stdout.count("→ exit"), 1,
                         "the wave's remaining payloads are not invoked")
        self.assertIn("role tech", r.stdout)
        self.assertIn("node tech", r.stdout)
        self.assertIn("exited 7", r.stdout)
        self.assertNotIn("no doc-state change", r.stdout)

    def test_raised_runner_exits_three_with_diagnostic(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec012b-"))
        d = grounding_fixture(self._tmp)
        real_run = subprocess.run
        shell_calls = []

        def raising_run(cmd, **kwargs):
            # The runner invocation is the only shell=True subprocess.run
            # (check.py/audit.py probes never use the shell).
            if kwargs.get("shell"):
                shell_calls.append(cmd)
                raise OSError("cannot spawn the runner")
            return real_run(cmd, **kwargs)

        buf = io.StringIO()
        with unittest.mock.patch.object(graph.subprocess, "run",
                                        side_effect=raising_run), \
                contextlib.redirect_stdout(buf):
            rc = graph.run_loop(d, None, "agentx run {prompt_file}", False,
                                None)
        self.assertEqual(rc, graph.RUNNER_FAILED_EXIT)
        self.assertEqual(len(shell_calls), 1, "fail-fast: one attempt only")
        self.assertIn("role tech", buf.getvalue())
        self.assertIn("node tech", buf.getvalue())
        self.assertIn("raised", buf.getvalue())
        self.assertNotIn("Traceback", buf.getvalue())

    def test_failing_runner_progresses_then_stops_at_later_wave(self):
        """A multi-wave run: wave 1's runners really land tech/qa, wave 2
        lands plan, wave 3's task-breaker fails — wave 3 is the last one
        started and the exit is nonzero."""
        self._tmp = Path(tempfile.mkdtemp(prefix="exec012c-"))
        d = grounding_fixture(self._tmp)
        self.seed_ok_outputs(d)
        task_seed = (
            "# Tasks: demo\n\n"
            "## Burndown\n| Phase | Total | Done | Verified |\n"
            "|-------|-------|------|----------|\n"
            "| 1     | 1     | 0    |          |\n"
            "| **Σ** | 1     | 0    |          |"
            "\n\n## Phase 1: multiply (FR-001)\n"
            "- [ ] T001 implement multiply in `repo/calc.py` (FR-001)\n")
        write(Path(f"{d}-seed-task-breaker.md"), task_seed)
        task_before = (d / "task.md").read_bytes()  # scaffold template
        runner = (f'python3 -c "import shutil,sys;r=sys.argv[1];'
                  f'm={{\'planner\':\'plan.md\',\'tech\':\'tech-spec.md\','
                  f'\'qa\':\'test.md\'}};'
                  f'sys.exit(1) if r==\'task-breaker\' else '
                  f'shutil.copy(sys.argv[2]+\'-seed-\'+r+\'.md\','
                  f' sys.argv[2]+\'/\'+m.get(r,\'x\'))" '
                  f'{{role}} {{spec_dir}}')
        r = run_cli(d, "--run", "--runner", runner)
        self.assertEqual(r.returncode, graph.RUNNER_FAILED_EXIT, r.stderr)
        self.assertEqual(r.stdout.count("== wave"), 3)
        self.assertIn("role task-breaker", r.stdout)
        self.assertIn("node tasks", r.stdout)
        self.assertIn("Milestone 1", (d / "plan.md").read_text(
            encoding="utf-8"), "wave 2 really ran")
        self.assertEqual((d / "task.md").read_bytes(), task_before,
                         "the failing runner wrote nothing")

    def seed_ok_outputs(self, spec_dir: Path) -> None:
        for role, text in (
            ("planner",
             "# Plan: demo\n\n## Milestone 1: multiply lands\n"
             "All FR-001 and FR-002 work lands here; checkpoint: pytest "
             "green.\n\n## Parallelization map\n- planner area: "
             "`repo/calc.py` disjoint from `repo/test_calc.py`\n"),
            ("tech",
             "# Tech spec: demo\n\n" + GROUNDED_BODY +
             "## Approach\nA plain function in the "
             "arithmetic module (FR-001).\n\n### D-001: plain function\n"
             "Context: small module. Decision: plain function. "
             "Consequences: none.\n\n" + SKIP_SECTION_BODY),
            ("qa",
             "# Test cases: demo\n\n## TC-001 — multiply\n"
             "- **Traces to**: FR-001\n"
             "- **Pass condition**: `python3 -c 'print(42)'` exits 0\n"),
        ):
            write(Path(f"{spec_dir}-seed-{role}.md"), text)

    def test_dry_run_with_failing_template_stays_exit_zero(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="exec012d-"))
        d = grounding_fixture(self._tmp)
        r = run_cli(d, "--run", "--dry-run", "--runner", "exit 7")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("stopping: runner", r.stdout)


class ExecutorCliValidationTests(unittest.TestCase):
    """Executor flags are bound to their mode: runner/dry-run/max-waves
    require --run; --emit-spawns and --run are separate modes; the wave
    bound must be positive. Violations are usage errors (exit 2)."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="execcli-"))
        cls.spec_dir = spec_only(cls._tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_runner_requires_run(self):
        self.assertEqual(
            run_cli(self.spec_dir, "--runner", "echo {prompt_file}").returncode,
            2)

    def test_dry_run_requires_run(self):
        self.assertEqual(run_cli(self.spec_dir, "--dry-run").returncode, 2)

    def test_emit_and_run_are_distinct_modes(self):
        self.assertEqual(
            run_cli(self.spec_dir, "--emit-spawns", "--run").returncode, 2)

    def test_max_waves_must_be_positive(self):
        self.assertEqual(
            run_cli(self.spec_dir, "--run", "--max-waves", "0").returncode, 2)

    def test_wave_dir_requires_emit_or_run(self):
        self.assertEqual(
            run_cli(self.spec_dir, "--wave-dir", "somewhere").returncode, 2)

    def test_repair_requires_emit_spawns(self):
        self.assertEqual(
            run_cli(self.spec_dir, "--repair", "tech").returncode, 2)
        self.assertEqual(
            run_cli(self.spec_dir, "--repair", "tech", "--run").returncode,
            2)

    def test_repair_rejects_unknown_and_non_repairable_nodes(self):
        self.assertEqual(
            run_cli(self.spec_dir, "--emit-spawns", "--repair",
                    "bogus").returncode, 2)
        self.assertEqual(
            run_cli(self.spec_dir, "--emit-spawns", "--repair",
                    "execute").returncode, 2)


class Graph019LaunchCheckTests(unittest.TestCase):
    """--launch-check — the dynamic-workflow launch advisory.
    Only a heavy span (a multi-payload wave, or any execute span) says
    launch_workflow; a pending human gate (clarify, an undetermined
    research-gate, approve, tick-commit), one light doc node, complete,
    and held are inline moves — a workflow launch there reads state once
    and stops seconds later, deciding nothing."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph019-"))
        # research-gate pending: filled spec.md only
        cls.gate_research = spec_only(cls._tmp / "a")
        # clarify pending: the same spec plus an open marker
        cls.gate_clarify = spec_only(cls._tmp / "b")
        write(cls.gate_clarify / "spec.md",
              (FIXTURE / "spec.md").read_text(encoding="utf-8")
              + "\nNEEDS CLARIFICATION: how should X behave?\n")
        # approve pending: the mini-spec fixture as committed (draft,
        # verify green)
        cls.gate_approve = copy_fixture(cls._tmp / "c")
        # tick-commit pending: everything landed unticked, Status approved
        cls.gate_tick = implemented_fixture(cls._tmp / "d")
        # complete: every task ticked + Status done → archive-ready
        cls.archive_ready = done_fixture(cls._tmp / "h")
        # single: tech and qa done, plan the whole frontier — one light
        # doc node
        cls.single_dir = copy_fixture(cls._tmp / "e")
        for f in ("plan.md", "task.md"):
            (cls.single_dir / f).unlink()
        # wave (execute span): approved + crafted tasks, execute
        # is the frontier (T001 runnable; T002 dep-chained; T003 at cap)
        cls.execute_dir = approved_fixture(cls._tmp / "f", "demo")
        # wave (grounding fan-out): real research → tech ∥ qa READY
        cls.analysis_dir = scaffold(cls._tmp / "g", "demo")
        write(cls.analysis_dir / "spec.md",
              (FIXTURE / "spec.md").read_text(encoding="utf-8"))
        write_research(cls.analysis_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def advisory(self, spec_dir):
        r = run_cli(spec_dir, "--launch-check")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_gate_weight_covers_every_pending_human_gate(self):
        for spec_dir, gate in (
                (self.gate_research, "research-gate"),
                (self.gate_clarify, "clarify"),
                (self.gate_approve, "approve"),
                (self.gate_tick, "tick-commit")):
            adv = self.advisory(spec_dir)
            self.assertEqual(adv["weight"], "gate", spec_dir)
            self.assertEqual(adv["gate"], gate)
            self.assertFalse(adv["launch_workflow"])
            self.assertEqual(adv["payloads"], 0)
            self.assertTrue(adv["reason"])

    def test_complete_weight_for_the_archive_ready_docset(self):
        adv = self.advisory(self.archive_ready)
        self.assertEqual(adv["weight"], "complete")
        self.assertFalse(adv["launch_workflow"])
        self.assertIn("archive-ready", adv["reason"])

    def test_single_weight_for_one_light_doc_node(self):
        adv = self.advisory(self.single_dir)
        self.assertEqual(adv["weight"], "single")
        self.assertFalse(adv["launch_workflow"])
        self.assertEqual(adv["frontier_agents"], ["plan"])
        self.assertEqual(adv["payloads"], 1)
        self.assertIn("--emit-spawns", adv["reason"])

    def test_wave_weight_for_the_execute_span(self):
        adv = self.advisory(self.execute_dir)
        self.assertEqual(adv["weight"], "wave")
        self.assertTrue(adv["launch_workflow"])
        self.assertEqual(adv["frontier_agents"], ["execute"])
        # one runnable task (T001) — execute is heavy even as one payload
        self.assertEqual(adv["payloads"], 1)

    def test_fast_mode_runs_a_tiny_execute_inline(self):
        d = scaffold(self._tmp / "fast", "demo")
        write(d / "spec.md", TINY_SPEC.replace(
            "**Effort**: standard\n", "**Effort**: standard\n**Mode**: fast\n"))
        set_status(d, "approved")
        adv = self.advisory(d)
        self.assertEqual(adv["weight"], "single")
        self.assertFalse(adv["launch_workflow"])
        self.assertIn("Mode: fast", adv["reason"])
        # the full tier ignores the header, and says so
        full = copy_fixture(self._tmp / "fast-full")
        write(full / "spec.md", (full / "spec.md").read_text(encoding="utf-8")
              .replace("**Status**:", "**Mode**: fast\n**Status**:", 1))
        st = compute(full)
        self.assertEqual(st["mode"], "standard")
        self.assertIn("only at Tier: tiny", st["mode_note"])

    def test_wave_weight_for_the_grounding_fan_out(self):
        adv = self.advisory(self.analysis_dir)
        self.assertEqual(adv["weight"], "wave")
        self.assertTrue(adv["launch_workflow"])
        self.assertEqual(sorted(adv["frontier_agents"]), ["qa", "tech"])
        self.assertEqual(adv["payloads"], 2)

    def test_held_and_complete_map_inline(self):
        st = compute(self.single_dir)
        st["frontier"] = []
        for name in st["nodes"]:
            st["nodes"][name]["state"] = (
                "done" if name == "spec" else "blocked")
        adv = graph.launch_check(st, self.single_dir, self.single_dir)
        self.assertEqual(adv["weight"], "held")
        self.assertFalse(adv["launch_workflow"])
        for name in st["nodes"]:
            st["nodes"][name]["state"] = "done"
        st["status"] = "done"  # else tick-commit is legitimately due
        adv = graph.launch_check(st, self.single_dir, self.single_dir)
        self.assertEqual(adv["weight"], "complete")
        self.assertFalse(adv["launch_workflow"])

    def test_json_shape_is_the_documented_contract(self):
        adv = self.advisory(self.execute_dir)
        self.assertEqual(set(adv), {"spec_dir", "launch_workflow", "gate",
                                    "frontier_agents", "payloads",
                                    "weight", "reason"})

    def test_pure_read_nothing_written(self):
        before = dir_checksum(self.execute_dir)
        self.advisory(self.execute_dir)
        self.assertEqual(dir_checksum(self.execute_dir), before)

    def test_mode_exclusivity(self):
        for flag in ("--state-json", "--emit-spawns", "--run"):
            self.assertEqual(
                run_cli(self.execute_dir, "--launch-check", flag).returncode,
                2, flag)


class Graph020PipelineShorteningTests(unittest.TestCase):
    """The pipeline shapes: effort tiering (the standard-tier design wave is
    designer ∥ qa), the delivery-pending reviewer payload with its
    approval-freeze base, the tick-commit pause's prove-and-tick need, and the
    scaffold's skip-marker research default."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph020-"))

        def analysis(tmp, effort):
            d = scaffold(tmp, "demo")
            write(d / "spec.md",
                  (FIXTURE / "spec.md").read_text(encoding="utf-8")
                  + f"\n**Effort**: {effort}\n")
            write_research(d)
            return d

        cls.standard = analysis(cls._tmp / "a", "standard")
        cls.large = analysis(cls._tmp / "b", "large")
        cls.landed = copy_fixture(cls._tmp / "c")
        set_status(cls.landed, "approved")
        write(cls.landed / "task.md", IMPLEMENTED_ALL_TASKS)
        cls.approve_pause = copy_fixture(cls._tmp / "e")
        cls.fresh = scaffold(cls._tmp / "d", "demo")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def payload_lines(self, spec_dir):
        r = run_cli(spec_dir, "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stderr)
        return [ln for ln in r.stdout.splitlines() if "   payload: " in ln]

    def test_state_json_carries_effort_with_large_default(self):
        self.assertEqual(compute(self.standard)["effort"], "standard")
        self.assertEqual(compute(self.large)["effort"], "large")
        # docsets with no effort field keep the full-wave graph
        self.assertEqual(compute(self.landed)["effort"], "large")
        # a fresh scaffold reads the template's default: standard
        self.assertEqual(compute(self.fresh)["effort"], "standard")
        # tiny is a contract Tier: as an effort it reads as the lightest
        self.assertEqual(
            graph.specstate.spec_effort("**Effort**: tiny\n"), "standard")

    def test_standard_collapses_the_design_wave_to_designer_plus_qa(self):
        # the standard tier's tech → plan stretch collapses into ONE merged
        # designer payload; qa stays separate: test.md always comes from an
        # implementation-blind qa spawn riding the same wave
        lines = self.payload_lines(self.standard)
        self.assertEqual(len(lines), 2, lines)
        self.assertIn("designer.md", lines[0])
        self.assertIn("role: designer", lines[0])
        self.assertIn("node: design", lines[0])
        self.assertIn("qa.md", lines[1])
        self.assertIn("role: qa", lines[1])
        self.assertIn("node: qa", lines[1])
        text = next(self.standard.glob("spawns/*/designer.md")).read_text(
            encoding="utf-8")
        # two lenses in authoring order, the protocol exactly once; tasks
        # waits for test.md and is never merged
        self.assertEqual(text.count("### agents/"), 1)  # architect once
        self.assertLess(text.index("## Carried lens — tech "),
                        text.index("## Carried lens — plan "))
        self.assertNotIn("## Carried lens — tasks ", text)
        self.assertEqual(text.count("## Shared protocol"), 1)
        self.assertIn("## Briefs — the architect archetype", text)
        self.assertIn("Effort: standard", text)
        self.assertNotIn("Tier: standard", text)
        self.assertIn("test.md belongs to the parallel qa spawn", text)
        # qa's own payload keeps the implementation-blindness contract
        qa_text = next(self.standard.glob("spawns/*/qa.md")).read_text(
            encoding="utf-8")
        self.assertIn("Read spec.md ONLY", qa_text)

    def test_merged_missing_brief_skip_names_the_real_file(self):
        # the merged designer item's brief field is None (it carries
        # briefs[]): a missing brief file must be named in the skip line,
        # never "agents/None" — here the architect archetype's brief
        # and the tester's brief are both unreadable, so every payload
        # takes the skip path
        real = graph.read_raw
        buf = io.StringIO()
        with unittest.mock.patch.object(
                graph, "read_raw",
                lambda p: None if p.name in ("architect.md", "tester.md")
                else real(p)), \
             contextlib.redirect_stdout(buf):
            written = graph.write_wave_payloads(
                compute(self.standard), self.standard,
                self.standard.parents[1], self._tmp / "skip-wave")
        self.assertEqual(written, [])
        self.assertIn("SKIPPED (brief not found: agents/architect.md)",
                      buf.getvalue())
        self.assertIn("SKIPPED (brief not found: agents/tester.md)",
                      buf.getvalue())
        self.assertNotIn("agents/None", buf.getvalue())

    def test_large_keeps_tech_and_qa_as_their_own_payloads(self):
        roles = sorted(ln.split("role: ")[1].split(",")[0]
                       for ln in self.payload_lines(self.large))
        self.assertEqual(roles, ["qa", "tech"])

    def test_repair_stays_single_role_at_standard_tier(self):
        # --repair always emits single-role payloads, never the merged designer one
        wave = self._tmp / "repair-wave"
        r = run_cli(self.standard, "--emit-spawns", "--repair", "plan",
                    "--wave-dir", str(wave))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(p.name for p in wave.glob("*.md")),
                         ["planner.md"])

    def test_standard_design_stretch_launches_as_a_wave(self):
        # the standard tier's design stretch is TWO payloads (merged designer plus
        # parallel implementation-blind qa), so it launches as a wave, never as a
        # "one light doc node" inline advisory
        r = run_cli(self.standard, "--launch-check")
        self.assertEqual(r.returncode, 0, r.stderr)
        adv = json.loads(r.stdout)
        self.assertEqual(adv["weight"], "wave")
        self.assertTrue(adv["launch_workflow"])
        self.assertEqual(adv["payloads"], 2)
        self.assertEqual(sorted(adv["frontier_agents"]), ["qa", "tech"])
        self.assertIn("2 payload(s)", adv["reason"])
        self.assertIn("heavy span", adv["reason"])

    def test_single_merged_design_payload_still_launches_and_names_briefs(self):
        # launch-check's single-design-payload branch: even
        # when qa has already ridden ahead and only the merged designer
        # remains, the design stretch launches — and its reason names the
        # two lenses, never the old single-brief blindness trade-off
        with unittest.mock.patch.object(
                graph, "frontier_payloads",
                return_value=[{"node": "design", "role": "designer"}]):
            adv = graph.launch_check(compute(self.standard), self.standard,
                                     self.standard.parents[1])
        self.assertEqual(adv["weight"], "wave")
        self.assertTrue(adv["launch_workflow"])
        self.assertEqual(adv["payloads"], 1)
        self.assertIn("two lenses (tech/plan)", adv["reason"])
        self.assertNotIn("blindness", adv["reason"])

    def test_delivery_pending_prepares_the_reviewer_payload(self):
        lines = self.payload_lines(self.landed)
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("reviewer-diff.md", lines[0])
        self.assertIn("role: reviewer", lines[0])
        self.assertIn("node: tick-commit", lines[0])
        text = next(self.landed.glob("spawns/*/reviewer-diff.md")).read_text(
            encoding="utf-8")
        self.assertIn("Mode: implementation-diff — the pre-tick "
                      "implementation review", text)
        # the non-git tmp records no approval freeze — the payload
        # anchors on the intended-files union, never git commands
        self.assertIn("Base: none (non-git — anchor the review on every "
                      "task's intended-files union instead)", text)
        self.assertNotIn("git -C", text)
        # the reviewer is the one protocol-exempt role
        self.assertNotIn("## Shared protocol", text)

    def test_reviewer_diff_arrives_as_a_file_beside_the_payload(self):
        # the reviewer holds no shell: the emit writes the diff since the
        # freeze anchor, and names the untracked files a diff omits
        root = self._tmp / "git"
        d = copy_fixture(root)

        def git(*args):
            return subprocess.run(
                ["git", "-C", str(root), "-c", "user.name=kit",
                 "-c", "user.email=kit@example.com", *args],
                check=True, capture_output=True, text=True).stdout.strip()

        git("init", "-q")
        git("add", "-A")
        git("commit", "-qm", "the approved docset")
        base = git("rev-parse", "--short", "HEAD")
        set_status(d, "approved")
        write(d / "task.md", IMPLEMENTED_ALL_TASKS)
        calc = root / "repo" / "calc.py"
        write(calc, calc.read_text(encoding="utf-8")
              + "\ndef multiply(a, b):\n    return a * b\n")
        write(root / "repo" / "brand_new.py", "NEW = 1\n")
        wave = root / "wave"
        r = run_cli(d, "--emit-spawns", "--wave-dir", str(wave))
        self.assertEqual(r.returncode, 0, r.stderr)
        payload = (wave / "reviewer-diff.md").read_text(encoding="utf-8")
        self.assertIn(f"the approval-freeze anchor `{base}`", payload)
        self.assertIn(str(wave / "reviewer-diff.patch"), payload)
        self.assertNotIn("git -C", payload)
        self.assertNotIn("run both", payload)
        self.assertNotIn("resolve BLOCKs", payload)
        diff = (wave / "reviewer-diff.patch").read_text(encoding="utf-8")
        self.assertIn("+def multiply(a, b):", diff)
        self.assertIn("#   repo/brand_new.py", diff)
        self.assertNotIn("reviewer-diff.md", diff,
                         "derived spawn payloads are not review input")

    def test_approve_is_the_pause_between_verify_and_execute(self):
        pause = graph.find_pause(compute(self.approve_pause))
        self.assertIsNotNone(pause)
        self.assertEqual(pause[0], "approve")
        self.assertIn("freeze.py", pause[1])

    def test_scaffold_ships_the_research_skip_marker(self):
        # its own scaffold — this test writes spec.md, and the shared
        # cls.fresh must stay pristine for the effort assertions
        fresh = scaffold(self._tmp / "f", "demo")
        self.assertFalse((fresh / "research.md").exists())
        tech = (fresh / "tech-spec.md").read_text(encoding="utf-8")
        self.assertIn("## Questions & options", tech)
        self.assertIn("### Questions", tech)
        self.assertIn("### Options summary", tech)
        questions = tech.split("\n### Questions\n", 1)[1].split(
            "\n### Options summary", 1)[0]
        self.assertIn("not applicable — no open questions at Stage 0",
                      questions)
        write(fresh / "spec.md",
              (FIXTURE / "spec.md").read_text(encoding="utf-8"))
        st = compute(fresh)
        self.assertEqual(st["nodes"]["research-gate"]["state"], "done")
        self.assertIn("skip", st["nodes"]["research-gate"]["reason"])
        # no undetermined pause on a fresh authored spec: tech ∥ qa are
        # the frontier immediately
        self.assertIsNone(graph.find_pause(st))
        self.assertEqual(sorted(st["frontier"]), ["qa", "tech"])

    def test_drafting_from_an_intent_leaves_the_research_gate_open(self):
        root = self._tmp / "g"
        d = root / "specs" / "demo"
        d.mkdir(parents=True)
        write(d / "intent.md", "# Intent: demo\n")

        def into_existing(tier):
            return subprocess.run(
                ["bash", str(SCAFFOLD), "--tier", tier, "--into-existing",
                 "demo", str(root)], capture_output=True, text=True)

        r = into_existing("full")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((d / "research.md").exists())
        tech = (d / "tech-spec.md").read_text(encoding="utf-8")
        self.assertIn("## Questions & options", tech)
        self.assertIn("### Questions", tech)
        self.assertNotIn("not applicable — no open questions at Stage 0", tech)
        self.assertNotIn("None — <why>", tech)
        self.assertEqual((d / "intent.md").read_text(encoding="utf-8"),
                         "# Intent: demo\n")
        self.assertTrue((root / "specs" / "INDEX.md").exists())
        self.assertTrue((root / "specs" / "CONSTITUTION.md").exists())
        # re-running over the filled dir overwrites nothing and still exits 0
        write(d / "spec.md", "drafted\n")
        self.assertEqual(into_existing("full").returncode, 0)
        self.assertEqual((d / "spec.md").read_text(encoding="utf-8"),
                         "drafted\n")
        # a second run never re-opens a section the session has filled
        write(d / "tech-spec.md", SKIP_SECTION)
        self.assertEqual(into_existing("full").returncode, 0)
        self.assertEqual((d / "tech-spec.md").read_text(encoding="utf-8"),
                         SKIP_SECTION)


class SpanPhaseTests(unittest.TestCase):
    """--span bounds which frontier payloads a
    run may touch — a filter only, never a node's ready/done vocabulary.
    Default full keeps bare-invocation semantics byte-identical; the two
    invocation-time gates refuse with exit 4 naming the blocking gate and
    recording an intake_refusal telemetry event under the running skill's
    own derived name; a drained shape span stops at the approve handoff."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="graphspan-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)
        self.store = self._tmp / "telemetry"
        self.store.mkdir()

    def run_span_cli(self, *args):
        env = dict(os.environ, KIT_TELEMETRY_DIR=str(self.store),
                   KIT_TELEMETRY="on")
        return subprocess.run(
            [sys.executable, str(GRAPH), *[str(a) for a in args]],
            capture_output=True, text=True, timeout=300, env=env)

    def telemetry_rows(self, event=None):
        p = self.store / f"{SKILL.name}.jsonl"
        if not p.exists():
            return []
        rows = [json.loads(ln) for ln in p.read_text().splitlines()]
        return [r for r in rows if event is None or r["event"] == event]

    def test_default_full_is_byte_identical_to_bare_invocation(self):
        d = grounding_fixture(self._tmp / "full")
        for argv in (("--emit-spawns",), ("--run", "--dry-run")):
            bare = self.run_span_cli(d, *argv)
            shutil.rmtree(d / "spawns", ignore_errors=True)
            spanfull = self.run_span_cli(d, *argv, "--span", "full")
            self.assertEqual(bare.returncode, 0, (argv, bare.stderr))
            self.assertEqual(spanfull.returncode, bare.returncode, argv)
            self.assertEqual(spanfull.stdout, bare.stdout, argv)

    def test_span_requires_an_executor_mode(self):
        d = spec_only(self._tmp / "mode")
        self.assertEqual(
            run_cli(d, "--span", "shape").returncode, 2)
        self.assertEqual(
            run_cli(d, "--span", "bogus", "--run").returncode, 2)
        self.assertEqual(
            run_cli(d, "--span", "shape", "--state-json").returncode, 2)

    def test_execute_span_refuses_without_approve_and_verify(self):
        draft = copy_fixture(self._tmp / "draft")  # verify done, approve READY
        r = self.run_span_cli(draft, "--span", "execute", "--emit-spawns")
        self.assertEqual(r.returncode, 4, r.stdout)
        self.assertIn("blocking gate approve", r.stdout)
        self.assertNotIn("blocking gate verify", r.stdout)
        self.assertEqual(self.telemetry_rows("intake_refusal")[-1]
                         ["payload"]["gates"], ["approve"])
        early = spec_only(self._tmp / "early")  # neither gate met
        r2 = self.run_span_cli(early, "--span", "execute", "--run")
        self.assertEqual(r2.returncode, 4, r2.stdout)
        self.assertIn("blocking gate approve", r2.stdout)
        self.assertIn("blocking gate verify", r2.stdout)
        self.assertEqual(self.telemetry_rows("intake_refusal")[-1]
                         ["payload"]["gates"], ["approve", "verify"])
        self.assertEqual(self.telemetry_rows("intake_refusal")[-1]
                         ["payload"]["span"], "execute")

    def test_intent_span_emits_only_the_scout_payload(self):
        d = spec_only(self._tmp / "scout")
        write(d / "intent.md", "# Intent: demo\n\naudience: <who is it for>\n")
        r = self.run_span_cli(d, "--emit-spawns", "--span", "intent")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            sorted(p.name for p in (d / "spawns" / "wave-1").glob("*.md")),
            ["analyst.md"])

    def test_shape_span_emits_authoring_never_implementer(self):
        approved = approved_fixture(self._tmp / "approved")
        r = self.run_span_cli(approved, "--emit-spawns", "--span", "shape")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("no shape-span agent payloads", r.stdout)
        self.assertFalse((approved / "spawns").exists())
        mid = grounding_fixture(self._tmp / "mid")
        r2 = self.run_span_cli(mid, "--emit-spawns", "--span", "shape")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(
            sorted(p.name for p in (mid / "spawns" / "wave-1").glob("*.md")),
            ["qa.md", "tech.md"])

    def test_shape_span_with_no_spec_awaits_intake_never_a_handoff(self):
        empty = self._tmp / "specs" / "raw-idea"
        empty.mkdir(parents=True)
        r = self.run_span_cli(empty, "--run", "--span", "shape")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("AWAITING: spec.md missing or empty", r.stdout)
        self.assertIn("route to `/spec-define raw-idea`", r.stdout)
        self.assertNotIn("span drained", r.stdout)

    def test_shape_span_hands_off_to_execute_only_once_approved(self):
        approved = approved_fixture(self._tmp / "approved")
        r = self.run_span_cli(approved, "--run", "--span", "shape")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("span drained — execute handoff", r.stdout)
        self.assertIn("/spec-build demo", r.stdout)
        # a red Code state holds the span: nothing to hand off
        held = copy_fixture(self._tmp / "held")
        write(held / "tech-spec.md", (held / "tech-spec.md").read_text(
            encoding="utf-8").replace("calc.py:add", "calc.py:absent_symbol"))
        r = self.run_span_cli(held, "--run", "--span", "shape")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("span held", r.stdout)
        self.assertNotIn("span drained", r.stdout)

    def test_drained_intent_span_hands_off_to_shape(self):
        d = spec_only(self._tmp / "drain-intent")  # intent SKIPPED, qa READY
        r = self.run_span_cli(d, "--run", "--span", "intent")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("span drained — shape handoff", r.stdout)
        self.assertIn("(frontier: qa)", r.stdout)
        self.assertFalse((d / "spawns").exists())
        # the intent span never decides research: the undetermined gate is
        # not its pause, and its researcher payload is not prepared
        self.assertNotIn("researcher", r.stdout)


class Exec009HonestStopTests(unittest.TestCase):
    """The unchanged-state stop after a doc wave is honest (spec-build
    D-038): the old text blamed 'the runner changed nothing', which is
    false whenever code changed but doc state did not — the message now
    names the move the orchestrator owes the frontier."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = Path(tempfile.mkdtemp(prefix="graph009-"))
        cls.half = copy_fixture(cls._tmp / "a")
        set_status(cls.half, "approved")
        # strip the authoring docs so the shape span's authoring wave is
        # the frontier — a doc wave a custom runner may run
        for name in ("plan.md", "tech-spec.md", "task.md", "test.md"):
            (cls.half / name).unlink()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_a_doc_wave_that_moved_nothing_stops_honestly(self):
        r = run_cli(self.half, "--run", "--span", "shape",
                    "--runner", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("== wave", r.stdout)  # a wave actually ran
        self.assertIn("doc state did not move after the wave", r.stdout)
        self.assertNotIn("the runner changed nothing", r.stdout)


TECH_DIGEST = ("tools: Read, Grep, Glob, Bash, Write, Edit\n"
               "digest: statuses 0 DONE / 0 PARTIAL / 3 TODO · approach one "
               "event bus · rejected direct calls · blast radius graph.py\n")
PLAN_DIGEST = ("digest: milestones 3: scaffold, wire, prove · parallel "
               "groups [T001, T002] · [T003] · serial spine T001 → T003\n")


def facts(row: dict) -> dict:
    """A ledger row without its timestamp and chain field — the literal
    a test compares."""
    return {k: v for k, v in row.items() if k not in ("ts", "prev")}


def chain_hash(row: dict) -> str:
    """The hash a ledger row chains from, computed here from the
    definition — sha256-12 of the row's sorted-key JSON without the
    chain fields — never with the code under test."""
    payload = {k: row[k] for k in sorted(row) if k not in ("prev", "chain")}
    return hashlib.sha256(json.dumps(payload, sort_keys=True)
                          .encode("utf-8")).hexdigest()[:12]


class RunLedgerTests(unittest.TestCase):
    """The run ledger in the authoring package (D-075): specs/<name>/
    runs/ledger.jsonl, one row per orchestrator event, never status.
    Every emitted payload is a `wave` row with the request's facts; a
    --run opens and closes the ledger with its stop reason; and every
    invocation that touches the spec sweeps digests/ first — a valid
    digest file gains the one provenance line its wave row vouches for.
    A report with nothing to sweep writes nothing."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="graph-ledger-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)
        self.spec_dir = grounding_fixture(self._tmp)

    def rows(self, spec_dir: Path | None = None) -> list[dict]:
        path = (spec_dir or self.spec_dir) / "runs" / "ledger.jsonl"
        if not path.is_file():
            return []
        return [json.loads(ln) for ln in
                path.read_text(encoding="utf-8").splitlines()]

    def test_a_report_with_nothing_to_sweep_writes_no_ledger(self):
        for argv in ([], ["--state-json"], ["--mermaid"],
                     ["--explain", "tech"], ["--launch-check"]):
            self.assertEqual(run_cli(self.spec_dir, *argv).returncode, 0)
        self.assertFalse((self.spec_dir / "runs").exists())

    def test_emit_writes_one_wave_row_per_payload_with_the_requests_facts(
            self):
        fingerprint = graph.freeze.docset_fingerprint(self.spec_dir)
        r = run_cli(self.spec_dir, "--emit-spawns", "--run-id", "r-1a2b",
                    "--harness", "zcode")
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = self.rows()
        self.assertEqual(sorted((row["event"], row["stem"]) for row in rows),
                         [("wave", "qa"), ("wave", "tech")])
        for stem, lens in (("tech", "tech"), ("qa", "qa")):
            row = next(row for row in rows if row["stem"] == stem)
            payload = self.spec_dir / "spawns" / "wave-1" / f"{stem}.md"
            self.assertEqual(facts(row), {
                "skill": "spec-design", "event": "wave", "run": "r-1a2b",
                "wave": 1, "node": stem, "role": stem, "lens": lens,
                "stem": stem, "payload": hashlib.sha256(payload.read_bytes())
                .hexdigest()[:12],
                "input": fingerprint, "model": "inherit",
                "model_step": "standard", "reasoning_effort": "high",
                "harness": "zcode"})
            self.assertEqual(list(row), [
                "ts", "skill", "event", "run", "wave", "node", "role", "lens",
                "stem", "payload", "input", "model", "model_step",
                "reasoning_effort", "harness",
                *(["prev"] if "prev" in row else [])])

    def test_a_run_opens_and_closes_the_ledger_with_its_stop_reason(self):
        r = run_cli(self.spec_dir, "--run", "--run-id", "r-3",
                    "--harness", "zcode")
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = self.rows()
        self.assertEqual([row["event"] for row in rows],
                         ["run_start", "wave", "wave", "run_end"])
        self.assertEqual(facts(rows[0]), {
            "skill": "spec-design", "event": "run_start", "run": "r-3",
            "harness": "zcode"})
        self.assertEqual(facts(rows[-1]), {
            "skill": "spec-design", "event": "run_end", "run": "r-3",
            "harness": "zcode", "outcome": "wave_emitted"})

        done = done_fixture(self._tmp / "done")
        r = run_cli(done, "--run", "--harness", "zcode")
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = self.rows(done)
        self.assertEqual([row["event"] for row in rows],
                         ["run_start", "run_end"])
        self.assertEqual(facts(rows[-1]), {
            "skill": "spec-design", "event": "run_end", "harness": "zcode",
            "outcome": "complete"})

        # --harness belongs to the two executor modes only
        self.assertEqual(
            run_cli(self.spec_dir, "--harness", "zcode").returncode, 2)

    def test_the_sweep_joins_a_digest_to_the_wave_row_of_its_payload(self):
        run_cli(self.spec_dir, "--emit-spawns", "--run-id", "r-1a2b",
                "--harness", "zcode")
        wave = next(row for row in self.rows() if row["stem"] == "tech")
        path = self.spec_dir / "digests" / "wave-1" / "tech.md"
        path.parent.mkdir(parents=True)
        write(path, TECH_DIGEST)
        r = run_cli(self.spec_dir, "--explain", "tech")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, "")
        rows = self.rows()
        self.assertEqual([row["event"] for row in rows],
                         ["wave", "wave", "digest"])
        digest = rows[-1]
        self.assertEqual(facts(digest), {
            "skill": "spec-design", "event": "digest", "run": "r-1a2b",
            "wave": 1, "role": "tech", "lens": "tech", "stem": "tech",
            "payload": wave["payload"], "input": wave["input"],
            "model": "inherit", "model_step": "standard",
            "reasoning_effort": "high", "harness": "zcode",
            "digest": hashlib.sha256(TECH_DIGEST.encode()).hexdigest()[:12],
            "tools-reported": "Bash, Edit, Glob, Grep, Read, Write"})
        self.assertEqual(path.read_text(encoding="utf-8"), TECH_DIGEST + (
            f"provenance: run r-1a2b · role tech · lens tech · model "
            f"inherit · harness zcode · payload {wave['payload']} · input "
            f"{wave['input']} · recorded {digest['ts']} · tools-reported "
            f"Bash, Edit, Glob, Grep, Read, Write\n"))

        # swept once: a later report appends neither a line nor a row
        run_cli(self.spec_dir)
        self.assertEqual(
            path.read_text(encoding="utf-8").count("provenance:"), 1)
        self.assertEqual(len(self.rows()), 3)

    def test_a_digest_under_another_lens_grammar_is_malformed(self):
        # the wave row names the lens, so tech.md is read with the tech
        # grammar alone: a plan-shaped line under it is left as it is
        run_cli(self.spec_dir, "--emit-spawns")
        path = self.spec_dir / "digests" / "wave-1" / "tech.md"
        path.parent.mkdir(parents=True)
        write(path, PLAN_DIGEST)
        r = run_cli(self.spec_dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"digest: malformed at {path} — ", r.stderr)
        self.assertIn("fix and run again: re-spawn the same payload to "
                      "rewrite its digest file", r.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), PLAN_DIGEST)
        rows = self.rows()
        self.assertEqual([row["event"] for row in rows],
                         ["wave", "wave", "digest_malformed"])
        self.assertEqual((rows[-1]["outcome"], rows[-1]["stem"],
                          rows[-1]["role"], rows[-1]["lens"]),
                         ("malformed", "tech", "tech", "tech"))

    def test_the_sweep_refuses_a_digest_whose_report_lacks_a_required_tool(
            self):
        # D-076: the architect's report holds no file writer — a failed
        # spawn: recorded once per content, named with its remedy, given
        # no provenance line, and never handed to a caller as malformed
        run_cli(self.spec_dir, "--emit-spawns", "--run-id", "r-1a2b",
                "--harness", "zcode")
        wave = next(row for row in self.rows() if row["stem"] == "tech")
        path = self.spec_dir / "digests" / "wave-1" / "tech.md"
        path.parent.mkdir(parents=True)
        body = "tools: Read, Grep, Glob\n" + TECH_DIGEST.split("\n", 1)[1]
        write(path, body)
        refusal = (
            "digest: capability handshake failed: architect reported tools "
            "`Glob, Grep, Read` — the architect role requires `Write or "
            "Edit` — spawn again on a type or harness that holds `Write or "
            "Edit`; a failed spawn, not a fix round — at "
            f"{path}: no provenance line is written and nothing reads this "
            "digest\n")
        for _ in range(2):
            r = run_cli(self.spec_dir)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stderr, refusal)
        self.assertEqual(path.read_text(encoding="utf-8"), body)
        rows = self.rows()
        self.assertEqual([row["event"] for row in rows],
                         ["wave", "wave", "capability_missing"])
        self.assertEqual(facts(rows[-1]), {
            "skill": "spec-design", "event": "capability_missing",
            "run": "r-1a2b", "wave": 1, "role": "tech", "lens": "tech",
            "stem": "tech", "payload": wave["payload"],
            "input": wave["input"], "model": "inherit",
            "model_step": "standard", "reasoning_effort": "high",
            "harness": "zcode",
            "digest": hashlib.sha256(body.encode()).hexdigest()[:12],
            "outcome": "Write or Edit",
            "tools-reported": "Glob, Grep, Read"})

        # the same digest with no report at all is refused the same way
        write(path, TECH_DIGEST.split("\n", 1)[1])
        r = run_cli(self.spec_dir)
        self.assertIn("architect reported tools `none` — the architect role "
                      "requires `Write or Edit`", r.stderr)
        self.assertEqual([row["event"] for row in self.rows()],
                         ["wave", "wave", "capability_missing",
                          "capability_missing"])

        # the refused file holds its node once the artifact is on disk
        write(self.spec_dir / "tech-spec.md", TECH_SPEC)
        s = compute(self.spec_dir)
        self.assertEqual(s["nodes"]["tech"]["state"], "blocked")
        self.assertIn("capability handshake failed: architect reported "
                      "tools `none`", s["nodes"]["tech"]["reason"])
        self.assertEqual(s["nodes"]["plan"]["state"], "blocked")


    def test_the_report_names_a_broken_ledger_chain(self):
        legacy = {"ts": "2026-11-13T10:00:00+00:00", "skill": "spec-design",
                  "event": "wave", "wave": 1, "stem": "tech"}
        chained = {**legacy, "ts": "2026-11-13T10:01:00+00:00", "wave": 2,
                   "stem": "planner", "prev": chain_hash(legacy)}
        appended = {k: v for k, v in chained.items() if k != "prev"}
        appended.update(ts="2026-11-13T10:02:00+00:00", stem="qa")
        path = self.spec_dir / "runs" / "ledger.jsonl"
        path.parent.mkdir(parents=True)
        path.write_text("".join(
            json.dumps(r) + "\n" for r in (legacy, chained, appended)),
            encoding="utf-8")
        r = run_cli(self.spec_dir)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("run ledger: 1 row-chain problem(s) — its rows are "
                      "not trustworthy evidence:", r.stdout)
        self.assertIn("line 3: appended without its `prev`", r.stdout)


TECH_SPEC = ("# Tech spec: demo\n\n" + GROUNDED_BODY +
             "## Approach\nA plain function in the arithmetic module "
             "(FR-001).\n\n### D-001: plain function\nContext: small "
             "module. Decision: plain function. Consequences: none.\n\n"
             + SKIP_SECTION_BODY)
TEST_SPEC = ("# Test cases: demo\n\n## TC-001 — multiply\n"
             "- **Traces to**: FR-001\n"
             "- **Pass condition**: `python3 -c 'print(42)'` exits 0\n")
PLAN = ("# Plan: demo\n\n## Milestone 1: multiply lands\n"
        "All FR-001 and FR-002 work lands here; checkpoint: pytest "
        "green.\n\n## Parallelization map\n- planner area: "
        "`repo/calc.py` disjoint from `repo/test_calc.py`\n")
TASKS = ("# Tasks: demo\n\n## Burndown\n| Phase | Total | Done | Verified |\n"
         "|-------|-------|------|----------|\n| 1     | 1     | 0    |"
         "          |\n| **Σ** | 1     | 0    |          |\n\n"
         "## Phase 1: multiply (FR-001)\n"
         "- [ ] T001 implement multiply in `repo/calc.py` (FR-001)\n")
QA_DIGEST = ("digest: TCs 1 · requirement coverage 1/2 · untestable none "
             "· UI tests none\n")

# The "agents" of a --run: each writes its artifact and its digest file
# from a seed beside the spec dir, and leaves a marker that it ran.
HOLD_RUNNER = """import re, shutil, sys
from pathlib import Path

role, spec_dir = sys.argv[1], Path(sys.argv[2])
prompt = Path(sys.argv[3]).read_text(encoding="utf-8")
wave = re.search(r"# Spawn payload .*? wave (\\d+)", prompt).group(1)
seeds = spec_dir.parent.parent / "seeds"
(seeds / f".ran-{role}").write_text(wave, encoding="utf-8")
docs = {"tech": "tech-spec.md", "qa": "test.md", "planner": "plan.md"}
shutil.copy(seeds / f"artifact-{role}.md", spec_dir / docs[role])
digests = spec_dir / "digests" / f"wave-{wave}"
digests.mkdir(parents=True, exist_ok=True)
(digests / f"{role}.md").write_text(
    "tools: Read, Grep, Glob, Bash, Write, Edit\\n"
    + (seeds / f"digest-{role}.md").read_text(encoding="utf-8"),
    encoding="utf-8")
"""


class RefusedDigestHoldTests(unittest.TestCase):
    """A digest file the orchestrator refuses holds the node its spawn
    answers: the artifact may be on disk, the node is neither done nor
    runnable, so the wave after it is not emitted — by --run, by
    --emit-spawns, or in the report's frontier. --run sweeps again
    before every wave after the first, because digests land between
    waves, and stops on the fix-and-run-again line. The approval is
    where an authoring digest becomes history: an approved spec is
    never held by one."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="digest-hold-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)
        self.spec_dir = grounding_fixture(self._tmp)
        self.seeds = self._tmp / "seeds"
        self.seeds.mkdir()
        for name, text in (("artifact-tech", TECH_SPEC),
                           ("artifact-qa", TEST_SPEC),
                           ("artifact-planner", PLAN),
                           ("digest-tech", PLAN_DIGEST),
                           ("digest-qa", QA_DIGEST)):
            write(self.seeds / f"{name}.md", text)
        self.refused = self.spec_dir / "digests" / "wave-1" / "tech.md"

    def rows(self) -> list[dict]:
        return [json.loads(ln) for ln in (
            self.spec_dir / "runs" / "ledger.jsonl").read_text(
                encoding="utf-8").splitlines()]

    def test_a_malformed_tech_digest_blocks_the_plan_wave(self):
        runner = write(self._tmp / "runner.py", HOLD_RUNNER)
        r = run_cli(self.spec_dir, "--run", "--runner",
                    f"{sys.executable} {runner} {{role}} {{spec_dir}} "
                    f"{{prompt_file}}")
        # wave 1 (tech ∥ qa) ran; the plan wave never started
        self.assertEqual(r.stdout.count("== wave"), 1, r.stdout + r.stderr)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("AWAITING ORCHESTRATOR: a refused digest holds tech",
                      r.stdout)
        self.assertIn(f"   tech: digest: malformed at {self.refused} — ",
                      r.stdout)
        self.assertIn("fix and run again: re-spawn the same payload to "
                      "rewrite its digest file", r.stdout)
        self.assertFalse((self.spec_dir / "spawns" / "wave-2").exists())
        self.assertFalse((self.seeds / ".ran-planner").exists())
        self.assertEqual([row["event"] for row in self.rows()], [
            "run_start", "wave", "wave", "digest", "digest_malformed",
            "run_end"])
        self.assertEqual(self.rows()[-1]["outcome"], "digest_refused")

        # the same state for every other mode: tech is not done, so
        # plan waits on it and nothing is emitted
        r = run_cli(self.spec_dir, "--state-json")
        n = json.loads(r.stdout)["nodes"]
        self.assertEqual(n["tech"]["state"], "blocked")
        self.assertIn(f"digest: malformed at {self.refused} — ",
                      n["tech"]["reason"])
        self.assertIn("fix and run again", n["tech"]["reason"])
        self.assertEqual(n["plan"]["state"], "blocked")
        self.assertIn("waiting on: tech", n["plan"]["reason"])
        self.assertEqual(n["verify"]["state"], "blocked")
        r = run_cli(self.spec_dir, "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([p.name for p in (
            self.spec_dir / "spawns").rglob("*.md")], ["qa.md", "tech.md"])
        r = run_cli(self.spec_dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"(?m)^  tech\s+blocked\s+its digest on "
                                 r"file is refused — digest: malformed at")
        self.assertIn("fix and run again", r.stdout)

    def test_the_approval_ends_the_hold(self):
        draft = copy_fixture(self._tmp / "draft", "draft")
        (draft / "digests" / "wave-1").mkdir(parents=True)
        write(draft / "digests" / "wave-1" / "tech.md", PLAN_DIGEST)
        self.assertEqual(compute(draft)["nodes"]["tech"]["state"],
                         "blocked")

        # the same refused file beside an approved docset is history:
        # the signed docset is the contract, not the author's report
        approved = approved_fixture(self._tmp / "approved", "approved")
        (approved / "digests" / "wave-1").mkdir(parents=True)
        write(approved / "digests" / "wave-1" / "tech.md", PLAN_DIGEST)
        s = compute(approved)
        self.assertEqual(s["nodes"]["tech"]["state"], "done")
        self.assertEqual(s["nodes"]["execute"]["state"], "READY")

    def test_a_digest_nobody_asked_for_holds_its_node(self):
        # a valid-grammar tech digest placed with no ledger row behind
        # it — hand-made, or left by a run whose ledger write failed —
        # is unverified: nothing vouches its content, and it holds tech
        # exactly as a refused digest does
        write(self.spec_dir / "tech-spec.md", TECH_SPEC)
        self.refused.parent.mkdir(parents=True, exist_ok=True)
        write(self.refused, TECH_DIGEST)
        s = compute(self.spec_dir)
        n = s["nodes"]
        self.assertEqual(n["tech"]["state"], "blocked")
        self.assertIn(f"digest: unverified at {self.refused}",
                      n["tech"]["reason"])
        self.assertIn("no ledger row records its digest", n["tech"]["reason"])
        self.assertIn("fix and run again", n["tech"]["reason"])
        self.assertEqual(n["plan"]["state"], "blocked")
        self.assertIn("waiting on: tech", n["plan"]["reason"])



class PayloadHandshakeTests(unittest.TestCase):
    """Every payload's first instruction is the `tools:` ask (spec-design
    D-076): the rule lives in protocol/shared-protocol.md, and the line
    that asks for the report sits once in each payload — after the header
    facts, before the input — in the self-contained and the native form."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="payload-handshake-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)
        self.spec_dir = grounding_fixture(self._tmp)

    def payloads(self, *flags: str) -> list[str]:
        r = run_cli(self.spec_dir, "--emit-spawns", *flags)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [path.read_text(encoding="utf-8") for path in sorted(
            (self.spec_dir / "spawns" / "wave-1").glob("*.md"))]

    def assert_opens_with_the_ask(self, text: str) -> None:
        lines = text.split("\n")
        self.assertEqual(text.count(graph.TOOLS_ASK), 1)
        at = lines.index(graph.TOOLS_ASK)
        # above it: the title, the derived-artifact note, the header facts
        self.assertTrue(all(not line or line.startswith(
            ("# ", "Generated by ", "- ")) for line in lines[:at]), lines[:at])
        self.assertEqual(lines[at + 1:at + 3], [
            "", "## Input payload (filled from doc state)"])

    def test_a_self_contained_payload_opens_with_the_tools_ask(self):
        for text in self.payloads():
            with self.subTest(title=text.splitlines()[0]):
                self.assert_opens_with_the_ask(text)

    def test_a_native_payload_opens_with_the_tools_ask(self):
        for text in self.payloads("--native-agents"):
            with self.subTest(title=text.splitlines()[0]):
                self.assert_opens_with_the_ask(text)


# --- the cross-spec claim registry (D-078) --------------------------------

LIVE_ROW = {"run": "r-alpha", "at": "2026-11-25T10:00:00Z",
            "paths": ["repo/calc.py"]}


def two_fixture_specs(tmp: Path) -> tuple[Path, Path]:
    """Approved copies of the fixture as specs/alpha and specs/beta in one
    repo: each T001 touches repo/calc.py, each T002 repo/test_calc.py."""
    alpha = copy_fixture(tmp, "alpha")
    beta = tmp / "specs" / "beta"
    shutil.copytree(FIXTURE, beta)
    shutil.copy(FIXTURE.parent / "CONSTITUTION.md",
                tmp / "specs" / "CONSTITUTION.md")
    set_status(alpha, "approved")
    set_status(beta, "approved")
    return alpha, beta


def seed_registry(tmp: Path, rows: dict) -> Path:
    """specs/.claims/registry.json as mark.py claim leaves it."""
    d = tmp / "specs" / ".claims"
    d.mkdir(parents=True, exist_ok=True)
    write(d / ".gitignore", "*\n")
    return write(d / "registry.json",
                 json.dumps(rows, indent=2, sort_keys=True) + "\n")


def claim_by_hand(spec_dir: Path, task_id: str) -> None:
    p = spec_dir / "task.md"
    write(p, p.read_text(encoding="utf-8").replace(
        f"{task_id} [P]", f"{task_id} [P] (in-progress)", 1))


class ClaimRegistryTests(unittest.TestCase):
    """With a live claim of another spec in specs/.claims/registry.json,
    a task whose files overlap it carries the same `deferred` a
    within-spec conflict writes, plus `held_by` naming the claim — in
    the state, the report, explain, and the emit, which writes it no
    payload. With no registry on disk the wave is exactly what it was."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="claims-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)
        self.alpha, self.beta = two_fixture_specs(self._tmp)
        self.registry = self._tmp / "specs" / ".claims" / "registry.json"

    def tasks(self, state: dict) -> dict:
        return {t["id"]: t for t in state["nodes"]["execute"]["tasks"]}

    def execute_payloads(self, state: dict) -> list[str]:
        return [i["filename"] for i in graph.frontier_payloads(
            state, self.beta, self._tmp) if i["node"] == "execute"]

    def test_no_registry_leaves_the_wave_as_it_was(self):
        state = compute(self.beta)
        tasks = self.tasks(state)
        self.assertEqual(sorted(tasks), ["T001", "T002"])
        for task in tasks.values():
            self.assertEqual(task["state"], "runnable")
            self.assertIsNone(task["deferred"])
            self.assertNotIn("held_by", task)
        self.assertEqual(self.execute_payloads(state),
                         ["implementer-T001.md", "implementer-T002.md"])
        self.assertFalse(self.registry.parent.exists())

    def test_a_live_claim_of_another_spec_defers_the_task_it_overlaps(self):
        seed_registry(self._tmp, {"alpha/T001": LIVE_ROW})
        claim_by_hand(self.alpha, "T001")
        state = compute(self.beta)
        tasks = self.tasks(state)
        self.assertEqual(tasks["T001"]["state"], "runnable")
        self.assertEqual(tasks["T001"]["deferred"],
                         "shares repo/calc.py with alpha/T001")
        self.assertEqual(tasks["T001"]["held_by"], "alpha/T001")
        self.assertIsNone(tasks["T002"]["deferred"])
        self.assertNotIn("held_by", tasks["T002"])
        self.assertEqual(frontier_of(state), ["execute"])
        self.assertEqual(self.execute_payloads(state),
                         ["implementer-T002.md"])

    def test_report_explain_state_and_emit_all_list_the_deferral(self):
        seed_registry(self._tmp, {"alpha/T001": LIVE_ROW})
        claim_by_hand(self.alpha, "T001")
        why = "shares repo/calc.py with alpha/T001"
        for mode in ([], ["--explain", "execute"]):
            with self.subTest(mode=mode):
                r = run_cli(self.beta, *mode)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn(f"[deferred: {why}]", r.stdout)
        r = run_cli(self.beta, "--state-json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        held = json.loads(r.stdout)["nodes"]["execute"]["tasks"][0]
        self.assertEqual((held["id"], held["deferred"], held["held_by"]),
                         ("T001", why, "alpha/T001"))
        r = run_cli(self.beta, "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"   deferred: T001 ({why})", r.stdout)
        self.assertNotIn("   deferred: T002", r.stdout)

    def test_a_wave_held_whole_awaits_the_orchestrator(self):
        seed_registry(self._tmp, {
            "alpha/T001": LIVE_ROW,
            "alpha/T002": {**LIVE_ROW, "paths": ["repo/test_calc.py"]}})
        claim_by_hand(self.alpha, "T001")
        claim_by_hand(self.alpha, "T002")
        r = run_cli(self.beta, "--emit-spawns")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("AWAITING ORCHESTRATOR: execute", r.stdout)
        self.assertIn("   deferred: T001 (shares repo/calc.py with "
                      "alpha/T001)", r.stdout)
        self.assertIn("   deferred: T002 (shares repo/test_calc.py with "
                      "alpha/T002)", r.stdout)
        self.assertIn("re-emit once that task lands or is released",
                      r.stdout)
        self.assertFalse((self.beta / "spawns").exists())

    def test_a_row_whose_task_is_no_longer_claimed_defers_nothing(self):
        seed_registry(self._tmp, {"alpha/T001": LIVE_ROW,
                                  "gone/T009": LIVE_ROW})
        before = self.registry.read_bytes()
        state = compute(self.beta)
        self.assertTrue(all(t["deferred"] is None
                            for t in self.tasks(state).values()))
        self.assertEqual(self.execute_payloads(state),
                         ["implementer-T001.md", "implementer-T002.md"])
        # a reader sweeps nothing: the next claim does
        self.assertEqual(self.registry.read_bytes(), before)
        self.assertEqual(list((self._tmp / "specs").glob("*.lock")), [])

    def test_the_specs_own_rows_are_its_doc_state_not_a_hold(self):
        seed_registry(self._tmp, {"beta/T001": LIVE_ROW})
        claim_by_hand(self.beta, "T001")
        tasks = self.tasks(compute(self.beta))
        self.assertEqual(tasks["T001"]["state"], "claimed")
        self.assertNotIn("held_by", tasks["T001"])
        self.assertIsNone(tasks["T002"]["deferred"])
        self.assertNotIn("held_by", tasks["T002"])

    def test_a_task_naming_no_files_is_held_by_any_live_claim(self):
        tasks = "# Tasks\n\n## Phase 1\n- [ ] T001 [P] first (FR-001)\n"
        for held, why in (
                ({"alpha/T001": ["repo/calc.py"]},
                 "no parseable Touches: — runs alone while alpha/T001 "
                 "is open"),
                ({"alpha/T001": []},
                 "alpha/T001 has no parseable Touches: and runs alone")):
            with self.subTest(held=held):
                ts = {t["id"]: t for t in graph.task_frontier(
                    graph.specstate.task_entries(tasks), held=held)}
                self.assertEqual(ts["T001"]["deferred"], why)
                self.assertEqual(ts["T001"]["held_by"], "alpha/T001")

    def test_a_live_claim_naming_no_files_holds_every_task(self):
        tasks = ("# Tasks\n\n## Phase 1\n- [ ] T001 [P] first (FR-001)\n"
                 "  - Touches:\n    - `repo/calc.py`\n")
        ts = {t["id"]: t for t in graph.task_frontier(
            graph.specstate.task_entries(tasks),
            held={"alpha/T003": []})}
        self.assertEqual(ts["T001"]["deferred"],
                         "alpha/T003 has no parseable Touches: and runs alone")
        self.assertEqual(ts["T001"]["held_by"], "alpha/T003")

    def test_a_held_off_task_takes_no_wave_mates_place(self):
        # T002 overlaps T001 on a file the other spec does not hold
        tasks = ("# Tasks\n\n## Phase 1\n"
                 "- [ ] T001 [P] first (FR-001)\n"
                 "  - Touches:\n    - `src/module/`\n    - `src/other.py`\n"
                 "- [ ] T002 [P] second (FR-001)\n"
                 "  - Touches:\n    - `src/other.py`\n")
        entries = graph.specstate.task_entries(tasks)
        alone = {t["id"]: t for t in graph.task_frontier(entries)}
        self.assertEqual(alone["T002"]["deferred"],
                         "shares src/other.py with T001")
        ts = {t["id"]: t for t in graph.task_frontier(
            entries, held={"alpha/T001": ["src/module/x.py"]})}
        self.assertEqual(ts["T001"]["deferred"],
                         "shares src/module/x.py with alpha/T001")
        self.assertEqual(ts["T001"]["held_by"], "alpha/T001")
        self.assertIsNone(ts["T002"]["deferred"])
        self.assertNotIn("held_by", ts["T002"])

    def test_the_first_live_claim_in_key_order_is_named(self):
        tasks = ("# Tasks\n\n## Phase 1\n"
                 "- [ ] T001 [P] first (FR-001)\n"
                 "  - Touches:\n    - `repo/calc.py`\n")
        ts = {t["id"]: t for t in graph.task_frontier(
            graph.specstate.task_entries(tasks),
            held={"zeta/T002": ["repo/calc.py"],
                  "alpha/T001": ["repo/"]})}
        self.assertEqual(ts["T001"]["deferred"],
                         "shares repo/calc.py with alpha/T001")

    def test_a_damaged_registry_refuses_every_mode(self):
        d = self._tmp / "specs" / ".claims"
        d.mkdir(parents=True)
        write(self.registry, "{not json")
        for mode in ([], ["--state-json"], ["--explain", "execute"],
                     ["--emit-spawns"], ["--mermaid"], ["--launch-check"]):
            with self.subTest(mode=mode):
                r = run_cli(self.beta, *mode)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertEqual(r.stdout, "")
                self.assertIn(str(self.registry), r.stderr)
                self.assertIn("remove or repair it", r.stderr)
        self.assertFalse((self.beta / "spawns").exists())

    def test_a_held_registry_lock_refuses_rather_than_reading_past_it(self):
        seed_registry(self._tmp, {"alpha/T001": LIVE_ROW})
        holder = self._tmp / "holder.py"
        write(holder, "import sys, time\n"
              f"sys.path.insert(0, {str(SCRIPTS)!r})\n"
              "import specstate\n"
              f"with specstate.claims_lock({str(self.beta)!r}):\n"
              "    print('held', flush=True)\n"
              "    time.sleep(8)\n")
        p = subprocess.Popen([sys.executable, str(holder)],
                             stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(p.stdout.readline().strip(), "held")
            r = run_cli(self.beta, "--state-json")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertEqual(r.stdout, "")
            self.assertIn("lock busy", r.stderr)
            self.assertIn(".claims.lock", r.stderr)
        finally:
            p.kill()
            p.wait()


class PayloadModelStepEffortTests(unittest.TestCase):
    """Universal `- Model step:` and `- Reasoning effort:` payload pair
    and `{effort}` runner placeholder (spec-design D-098)."""

    def test_model_steps_table_covers_every_spawn_node(self):
        expected = {
            "intent", "research", "constitution", "tech", "design",
            "plan", "qa", "tasks", "approve", "execute", "tick-commit",
        }
        self.assertEqual(set(graph.MODEL_STEPS), expected)
        self.assertEqual(graph.MODEL_STEPS["intent"], (None, "medium"))
        self.assertEqual(graph.MODEL_STEPS["constitution"], (None, "medium"))

    def test_build_payload_emits_step_and_effort_after_skill_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec_dir = Path(tmp) / "specs" / "demo"
            spec_dir.mkdir(parents=True)
            (spec_dir / "spec.md").write_text(
                "# Spec\n\n**Status**: draft\n", encoding="utf-8")
            item = graph.repair_item("tech")
            text = graph.build_payload(item, spec_dir, Path(tmp), wave=1)
            self.assertIsNotNone(text)
            header = text.split("## Input payload", 1)[0]
            self.assertIn("- Model step: standard\n- Reasoning effort: high\n",
                          header)
            self.assertLess(header.index("- skill_dir:"),
                            header.index("- Model step:"))
            self.assertLess(header.index("- Reasoning effort:"),
                            header.index(graph.TOOLS_ASK))

    def test_constitution_node_overrides_effort_to_medium(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec_dir = Path(tmp) / "specs" / "demo"
            spec_dir.mkdir(parents=True)
            item = graph.repair_item("constitution")
            text = graph.build_payload(item, spec_dir, Path(tmp), wave=1)
            self.assertIsNotNone(text)
            header = text.split("## Input payload", 1)[0]
            self.assertIn("- Model step: standard\n- Reasoning effort: medium\n",
                          header)

    def test_auditor_and_analyst_nodes_resolve_quality_first_steps(self):
        # D-100: analyst moved from sonnet to inherit (effort high, with
        # intent/constitution overridden to medium); auditor carries
        # model-step: step-up and effort: high.
        expected = {
            "research": ("standard", "high"),
            "constitution": ("standard", "medium"),
            "tech": ("standard", "high"),
            "plan": ("standard", "high"),
            "qa": ("standard", "high"),
            "tasks": ("standard", "high"),
            "approve": ("step-up", "high"),
        }
        for node, want in expected.items():
            with self.subTest(node=node):
                item = graph.repair_item(node)
                self.assertEqual(graph.payload_step_effort(item), want)

    def test_substitute_replaces_effort_beside_model(self):
        out = graph.substitute(
            "run --model {model} --effort {effort} --role {role} {prompt_file}",
            Path("/tmp/p.md"), "tech", Path("/tmp/s"), Path("/tmp/k"),
            "inherit", "medium")
        self.assertEqual(
            out, "run --model inherit --effort medium --role tech /tmp/p.md")


class WaveWidthTests(unittest.TestCase):
    """WAVE_WIDTH and --wave-width N (spec-design D-102, spec-build D-077):
    the wave is emitted whole; the emit line names the active width and the
    message count, 0 lifts the bound, and invalid flag usage is refused."""

    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp(prefix="wave-width-"))
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)
        self.spec_dir = grounding_fixture(self._tmp)

    def test_default_wave_width_constant_is_five(self):
        self.assertEqual(graph.specstate.WAVE_WIDTH, 5)

    def test_emit_line_states_default_width_and_message_count(self):
        r = run_cli(self.spec_dir, "--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(
            "wave emitted — spawn these payloads at most 5 per message "
            "(1 message(s);", r.stdout)
        self.assertIn("then re-run after the last message", r.stdout)

    def test_custom_wave_width_chunks_message_count_without_shrinking_wave(
            self):
        # grounding_fixture emits 2 payloads (tech, qa); width 1 -> 2 messages,
        # while both payloads are still written in the same wave
        r = run_cli(self.spec_dir, "--run", "--wave-width", "1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(
            "wave emitted — spawn these payloads at most 1 per message "
            "(2 message(s);", r.stdout)
        self.assertIn("then re-run after the last message", r.stdout)
        wave_files = sorted((self.spec_dir / "spawns" / "wave-1").glob("*.md"))
        self.assertEqual([p.name for p in wave_files], ["qa.md", "tech.md"])

    def test_wave_width_zero_lifts_the_bound(self):
        r = run_cli(self.spec_dir, "--run", "--wave-width", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(
            "wave emitted — spawn these payloads in one message "
            "(1 message, width unbounded;", r.stdout)
        self.assertNotIn("at most 0 per message", r.stdout)

    def test_wave_width_refused_without_run_or_below_zero(self):
        for args in (
            ["--wave-width", "3"],
            ["--wave-width", "5"],
            ["--emit-spawns", "--wave-width", "3"],
        ):
            with self.subTest(args=args):
                r = run_cli(self.spec_dir, *args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--wave-width requires --run", r.stderr)

        r = run_cli(self.spec_dir, "--run", "--wave-width", "-1")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("--wave-width must be >= 0", r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
