"""Kit parity: the shared graph.py closure stays byte-identical in every
graph.py-shipping skill, and each skill ships only its span's archetypes.
"""
import hashlib
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PARITY = REPO_ROOT / "tools" / "parity.py"

_spec = importlib.util.spec_from_file_location("parity_tool", PARITY)
parity = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(parity)

GRAPH_SKILLS = sorted(
    p.parent.parent.name
    for p in (REPO_ROOT / "skills").glob("*/scripts/graph.py"))
CLOSURE = parity.closure()


class DiscoveryTests(unittest.TestCase):
    def test_graph_shipping_skills_pinned_exactly(self):
        # discovery is keyed on graph.py shipping, never a hand list
        self.assertEqual(
            GRAPH_SKILLS,
            ["spec-build", "spec-define", "spec-design"])


class ArchetypeParityTests(unittest.TestCase):
    """Each skill ships only the archetypes its span spawns; a brief
    shipped by several skills is byte-shared — sync.sh refuses a
    divergent install, this fails it in CI first."""

    LIGHT_FORM_TWINS = {
        "agents/spec-review-correctness.md",
        "agents/spec-review-security.md",
        "agents/spec-review-quality.md",
        "protocol/panel-protocol.md",
    }
    SHIPPED = {
        "spec-define": {"agents/analyst.md", "protocol/lenses.md",
                        "protocol/shared-protocol.md"},
        "spec-design": {"agents/analyst.md", "agents/architect.md",
                        "agents/tester.md", "agents/auditor.md",
                        "protocol/lenses.md", "protocol/shared-protocol.md"},
        "spec-build": {"agents/developer.md", "agents/auditor.md",
                       "protocol/shared-protocol.md"} | LIGHT_FORM_TWINS,
    }
    SPAN_LOCAL = {"protocol/lenses.md"}

    def test_each_skill_ships_only_its_span_archetypes(self):
        for skill, want in self.SHIPPED.items():
            root = REPO_ROOT / "skills" / skill
            got = {str(p.relative_to(root))
                   for d in ("agents", "protocol")
                   for p in (root / d).glob("*.md")}
            self.assertEqual(got, want, skill)

    def test_shared_briefs_identical_across_the_trio(self):
        owners: dict[str, list[Path]] = {}
        for skill, names in self.SHIPPED.items():
            for name in names - self.SPAN_LOCAL:
                owners.setdefault(name, []).append(
                    REPO_ROOT / "skills" / skill / name)
        for name, paths in owners.items():
            with self.subTest(brief=name):
                digests = {hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in paths}
                self.assertEqual(len(digests), 1, paths)

    def test_spec_build_light_form_twins_match_spec_review(self):
        """spec-build ships spec-review's three lens briefs and
        panel-protocol.md as byte-identical twins (spec-build D-079):
        edit spec-review's, then copy it over."""
        for rel in sorted(self.LIGHT_FORM_TWINS):
            with self.subTest(twin=rel):
                master = REPO_ROOT / "skills" / "spec-review" / rel
                copy = REPO_ROOT / "skills" / "spec-build" / rel
                self.assertEqual(master.read_bytes(), copy.read_bytes(),
                                 f"{copy} diverged from {master}")


class ParityTests(unittest.TestCase):
    def test_closure_files_byte_identical_across_master_and_replicas(self):
        for name in CLOSURE:
            with self.subTest(closure_file=name):
                shas = {
                    hashlib.sha256(
                        (REPO_ROOT / "skills" / skill / "scripts" / name)
                        .read_bytes()).hexdigest()
                    for skill in GRAPH_SKILLS}
                self.assertEqual(len(shas), 1, f"{name} diverged")


class GateCopyParityTests(unittest.TestCase):
    """spec-build's regression gate is spec-review's gate, shipped as a
    byte-identical copy: edit spec-review's, then copy it over."""

    def test_spec_build_gate_copies_match_spec_review(self):
        for name in ("gate.sh", "gate_helpers.py"):
            with self.subTest(script=name):
                master = REPO_ROOT / "skills" / "spec-review" / "scripts" / name
                copy = REPO_ROOT / "skills" / "spec-build" / "scripts" / name
                self.assertEqual(master.read_bytes(), copy.read_bytes(),
                                 f"{copy} diverged from {master}")


DIGEST_SCHEMA = "digests.py"
DIGEST_SCHEMA_SKILLS = ["spec-build", "spec-define", "spec-design",
                        "spec-discover", "spec-release", "spec-ship"]


class DigestSchemaParityTests(unittest.TestCase):
    """digests.py ships byte-identically in every skill whose roles have
    a digest grammar; spec-review ships none — its roles return finding
    carriers the oracle parses. Edit the spec-design master, then
    `python3 tools/parity.py` (the closure) and copy it over."""

    def test_exactly_the_digest_grammar_skills_ship_the_module(self):
        shipped = sorted(
            p.parent.parent.name
            for p in (REPO_ROOT / "skills").glob(f"*/scripts/{DIGEST_SCHEMA}"))
        self.assertEqual(shipped, DIGEST_SCHEMA_SKILLS)

    def test_every_copy_is_byte_identical_to_the_master(self):
        master = (REPO_ROOT / "skills" / "spec-design" / "scripts"
                  / DIGEST_SCHEMA).read_bytes()
        for skill in DIGEST_SCHEMA_SKILLS:
            with self.subTest(skill=skill):
                copy = (REPO_ROOT / "skills" / skill / "scripts"
                        / DIGEST_SCHEMA)
                self.assertEqual(copy.read_bytes(), master,
                                 f"{copy} diverged from the master")


MODEL_STEPS_REF = "references/model-steps.md"
ALL_SKILLS = ["spec-build", "spec-define", "spec-design", "spec-discover",
              "spec-release", "spec-review", "spec-ship"]


class ModelStepsParityTests(unittest.TestCase):
    """references/model-steps.md ships byte-identically across all seven
    skills (spec-design D-101)."""

    def test_all_seven_skills_ship_model_steps_reference(self):
        shipped = sorted(
            p.parent.parent.name
            for p in (REPO_ROOT / "skills").glob(f"*/{MODEL_STEPS_REF}"))
        self.assertEqual(shipped, ALL_SKILLS)

    def test_every_copy_is_byte_identical_to_the_master(self):
        master = (REPO_ROOT / "skills" / "spec-design"
                  / MODEL_STEPS_REF).read_bytes()
        for skill in ALL_SKILLS:
            with self.subTest(skill=skill):
                copy = REPO_ROOT / "skills" / skill / MODEL_STEPS_REF
                self.assertEqual(copy.read_bytes(), master,
                                 f"{copy} diverged from the master")


class DivergenceFixtureTests(unittest.TestCase):
    def test_mutated_replica_byte_fails_check_and_real_tree_is_green(self):
        tmp = Path(tempfile.mkdtemp(prefix="parity-test-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        shutil.copytree(REPO_ROOT, repo, ignore=shutil.ignore_patterns(
            ".git", ".DS_Store", "__pycache__"))
        victim = repo / "skills" / "spec-define" / "scripts" / "graph.py"
        mutated = bytearray(victim.read_bytes())
        mutated[-1] ^= 1
        victim.write_bytes(bytes(mutated))
        r = subprocess.run(
            [sys.executable, str(repo / "tools" / "parity.py"), "--check"],
            capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("DRIFT", r.stdout)
        self.assertIn("skills/spec-define/scripts/graph.py", r.stdout)
        real = subprocess.run(
            [sys.executable, str(PARITY), "--check"],
            capture_output=True, text=True, timeout=300)
        self.assertEqual(real.returncode, 0, real.stdout + real.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
