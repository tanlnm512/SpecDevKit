"""Tests for scripts/docstate.py readers, tiny-tier parsing, contract
fingerprint invariants, and ledger chain verification."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = TESTS_DIR.parent / "scripts"
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import _fixture  # noqa: E402
import docstate  # noqa: E402


class TestDocstate(unittest.TestCase):
    def setUp(self) -> None:
        self._cleanup: list[Path] = []

    def tearDown(self) -> None:
        for path in self._cleanup:
            shutil.rmtree(path, ignore_errors=True)

    def _make_repo(self) -> _fixture.RepoFixture:
        fx = _fixture.make_repo()
        self._cleanup.append(fx.root)
        return fx

    def _make_dir(self) -> Path:
        path = Path(tempfile.mkdtemp(prefix="spec-factory-docstate-"))
        self._cleanup.append(path)
        return path

    def test_missing_files_read_not_existing(self) -> None:
        empty = self._make_dir()
        for reader in (
            docstate.read_intent,
            docstate.read_spec,
            docstate.read_tasks,
            docstate.read_tests,
        ):
            self.assertEqual(reader(empty), {"exists": False})

    def test_scaffold_parses_real_entries_and_ignores_commented_examples(
        self,
    ) -> None:
        fx = self._make_repo()
        tasks = docstate.read_tasks(fx.spec_dir)
        self.assertTrue(tasks["exists"])
        self.assertEqual([e["id"] for e in tasks["entries"]], ["T001", "T002"])
        t1, t2 = tasks["entries"]
        self.assertEqual(t2["after"], ["T001"])
        self.assertEqual(t1["proves"], ["TC-001"])
        self.assertEqual(t2["proves"], ["TC-002"])

        tests = docstate.read_tests(fx.spec_dir)
        self.assertTrue(tests["exists"])
        self.assertEqual(
            [tc["id"] for tc in tests["entries"]], ["TC-001", "TC-002"]
        )

    def test_placeholder_gate_sees_every_shipped_template_token(
        self,
    ) -> None:
        # Deliberately over-broad oracle: an independent count of what
        # the shipped templates hold, so a blind spot in PLACEHOLDER
        # cannot hide a token the gate must see.
        oracle = re.compile(r"(?<!\w)<[A-Za-z][^<>]*?>")
        for path in sorted(_fixture.TEMPLATES.glob("*.md")):
            with self.subTest(path.name):
                body = docstate.strip_comments(
                    path.read_text(encoding="utf-8"))
                self.assertEqual(docstate.PLACEHOLDER.findall(body),
                                 oracle.findall(body))

    def test_placeholder_gate_sees_the_shapes_the_old_gate_missed(
        self,
    ) -> None:
        for token in ("<YYYY-MM-DD>", "<FR-001 short description>",
                      "<Area>"):
            self.assertIsNotNone(docstate.PLACEHOLDER.search(token), token)
        self.assertIsNotNone(docstate.PLACEHOLDER.search(
            "## Problem\n<The problem or opportunity in the user's words "
            "— what hurts, for whom,\nand the cost of the status quo.>"))

    def test_task_markers_done_and_struck(self) -> None:
        fx = self._make_repo()
        tasks_path = fx.spec_dir / "tasks.md"
        original = tasks_path.read_text(encoding="utf-8")
        base_line = "- [ ] T001 x (FR-001)"
        self.assertIn(base_line, original)

        def entry_for(replacement: str) -> dict:
            tasks_path.write_text(
                original.replace(base_line, replacement, 1), encoding="utf-8"
            )
            entries = docstate.read_tasks(fx.spec_dir)["entries"]
            return next(e for e in entries if e["id"] == "T001")

        inprog = entry_for("- [ ] T001 (in-progress) x (FR-001)")
        self.assertTrue(inprog["in_progress"])
        self.assertFalse(inprog["implemented"])
        self.assertFalse(inprog["done"])
        self.assertFalse(inprog["struck"])
        self.assertIsNone(inprog["open_round"])

        impl = entry_for("- [ ] T001 (implemented) x (FR-001)")
        self.assertTrue(impl["implemented"])
        self.assertFalse(impl["in_progress"])

        fix_open = entry_for("- [ ] T001 (implemented) (fix 1/3) x (FR-001)")
        self.assertEqual(fix_open["open_round"], 1)
        self.assertEqual(fix_open["closed_rounds"], [])

        fix_closed = entry_for(
            "- [ ] T001 (implemented) (fix 1/3) (fixed 1/3) x (FR-001)"
        )
        self.assertIsNone(fix_closed["open_round"])
        self.assertEqual(fix_closed["closed_rounds"], [1])

        done = entry_for("- [x] T001 (implemented) x (FR-001)")
        self.assertTrue(done["done"])

        struck = entry_for("- [ ] ~~T001 x (FR-001)~~ (D-001)")
        self.assertTrue(struck["struck"])

    def test_tiny_tier_parses_inline_tasks_and_tests(self) -> None:
        spec_dir = self._make_dir()
        spec_path = spec_dir / "spec.md"
        spec_path.write_text(
            "# Spec: tiny-demo\n\n"
            "**Status**: draft\n"
            "**Type**: feature\n"
            "**Tier**: tiny\n"
            "**Risk**: low\n"
            "**Checks**: `true`\n\n"
            "## Requirements\n"
            "- **FR-001**: The system shall work.\n\n"
            "## Tasks\n"
            "<!--\n- [ ] T001 Commented example (FR-001)\n-->\n"
            "- [ ] T001 Do the thing (FR-001)\n"
            "  Touches: `src/x.py`\n"
            "  Proves: TC-001\n\n"
            "## Tests\n"
            "### TC-001 — Basic proof\n"
            "- **Proves**: FR-001\n"
            "- **Given** a **When** b **Then** c\n"
            "- **Proof**: `true`\n",
            encoding="utf-8",
        )
        tasks = docstate.read_tasks(spec_dir)
        self.assertTrue(tasks["exists"])
        self.assertEqual(tasks["path"], spec_path)
        self.assertEqual([e["id"] for e in tasks["entries"]], ["T001"])
        holder_lines = tasks["text"].splitlines()
        self.assertTrue(
            holder_lines[tasks["entries"][0]["line"]].startswith("- [ ] T001")
        )

        tests = docstate.read_tests(spec_dir)
        self.assertTrue(tests["exists"])
        self.assertEqual(tests["path"], spec_path)
        self.assertEqual([tc["id"] for tc in tests["entries"]], ["TC-001"])

    def test_contract_fingerprint_bookkeeping_vs_contract_edits(self) -> None:
        fx = self._make_repo()
        spec_path = fx.spec_dir / "spec.md"
        tasks_path = fx.spec_dir / "tasks.md"

        spec_approved = spec_path.read_text(encoding="utf-8").replace(
            "**Status**: draft", "**Status**: approved", 1
        )
        spec_path.write_text(spec_approved, encoding="utf-8")
        tasks_orig = tasks_path.read_text(encoding="utf-8")
        base_fp = docstate.contract_fingerprint(fx.spec_dir)

        # Bookkeeping changes must not alter the fingerprint.
        tasks_path.write_text(
            tasks_orig.replace(
                "- [ ] T001 x (FR-001)",
                "- [ ] T001 (implemented) (fix 1/3) (fixed 1/3) x (FR-001)",
                1,
            ),
            encoding="utf-8",
        )
        self.assertEqual(docstate.contract_fingerprint(fx.spec_dir), base_fp)

        tasks_path.write_text(
            tasks_orig.replace("- [ ] T001", "- [x] T001", 1),
            encoding="utf-8",
        )
        self.assertEqual(docstate.contract_fingerprint(fx.spec_dir), base_fp)

        tasks_path.write_text(
            tasks_orig.replace(
                "**Spec**: [spec.md](spec.md)\n",
                "**Spec**: [spec.md](spec.md)\n"
                "**Delivered**: commit @ abc1234\n",
                1,
            ),
            encoding="utf-8",
        )
        self.assertEqual(docstate.contract_fingerprint(fx.spec_dir), base_fp)

        tasks_path.write_text(tasks_orig, encoding="utf-8")
        spec_path.write_text(
            spec_approved.replace(
                "**Status**: approved", "**Status**: done", 1
            ),
            encoding="utf-8",
        )
        self.assertEqual(docstate.contract_fingerprint(fx.spec_dir), base_fp)

        # Contract edits must alter the fingerprint.
        spec_path.write_text(
            spec_approved.replace(
                "- **FR-001**: The system shall x.",
                "- **FR-001**: The system shall y.",
                1,
            ),
            encoding="utf-8",
        )
        self.assertNotEqual(docstate.contract_fingerprint(fx.spec_dir), base_fp)
        spec_path.write_text(spec_approved, encoding="utf-8")

        tasks_path.write_text(
            tasks_orig.replace("`src/x.py`", "`src/y.py`", 1),
            encoding="utf-8",
        )
        self.assertNotEqual(docstate.contract_fingerprint(fx.spec_dir), base_fp)

        tasks_path.write_text(
            tasks_orig.replace(
                "- [ ] T001 x (FR-001)",
                "- [ ] ~~T001 x (FR-001)~~ (D-001)",
                1,
            ),
            encoding="utf-8",
        )
        self.assertNotEqual(docstate.contract_fingerprint(fx.spec_dir), base_fp)

    def test_read_ledger_chain_valid_and_tamper_detected(self) -> None:
        spec_dir = self._make_dir()
        runs_dir = spec_dir / "runs"
        runs_dir.mkdir(parents=True)
        ledger_path = runs_dir / "ledger.jsonl"

        def make_row(ts: str, kind: str, data: dict, prev: str) -> dict:
            body = {
                "ts": ts,
                "kind": kind,
                "spec": "demo",
                "data": data,
                "prev": prev,
            }
            canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
            sha = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            return {**body, "sha": sha}

        row1 = make_row(
            "2026-12-03T00:00:00Z", "lock", {"fingerprint": "abc"}, "genesis"
        )
        row2 = make_row(
            "2026-12-03T00:01:00Z",
            "wave",
            {"action": "claim", "task": "T001"},
            row1["sha"],
        )
        ledger_path.write_text(
            json.dumps(row1) + "\n" + json.dumps(row2) + "\n",
            encoding="utf-8",
        )

        good = docstate.read_ledger(spec_dir)
        self.assertTrue(good["exists"])
        self.assertEqual(len(good["rows"]), 2)
        self.assertTrue(good["valid"])
        self.assertIsNone(good["problem"])

        tampered_row2 = dict(row2, data={"action": "claim", "task": "T002"})
        ledger_path.write_text(
            json.dumps(row1) + "\n" + json.dumps(tampered_row2) + "\n",
            encoding="utf-8",
        )
        bad = docstate.read_ledger(spec_dir)
        self.assertFalse(bad["valid"])
        self.assertIsNotNone(bad["problem"])
        self.assertIn("row 2", bad["problem"])

    def test_manual_proof_reason_strips_its_separator(self) -> None:
        def why(proof: str) -> str | None:
            cases = docstate._parse_test_cases(
                ["### TC-001 — Locks the user out",
                 "- **Proves**: FR-001",
                 f"- **Proof**: {proof}"])
            return cases[0]["manual_why"]

        self.assertEqual(why("MANUAL — no browser automation"),
                         "no browser automation")
        self.assertEqual(why("MANUAL - no browser automation"),
                         "no browser automation")
        self.assertIsNone(why("MANUAL"))

    def test_bracket_only_touches_expand_as_literal_paths(self) -> None:
        root = self._make_dir()
        page = root / "app2" / "i" / "page.tsx"
        page.parent.mkdir(parents=True)
        page.write_text("export default null;\n", encoding="utf-8")
        # A bracket-only entry is a literal path (run.md), not a glob:
        # a sibling the character class would match must not join, and
        # a bracketed path with nothing on disk must not be dropped.
        self.assertEqual(
            docstate.expand_touches(root, ["app2/[id]/page.tsx"]),
            {"app2/[id]/page.tsx"})
        self.assertEqual(
            docstate.expand_touches(root, ["app4/[id]/page.tsx"]),
            {"app4/[id]/page.tsx"})
        self.assertEqual(
            docstate.expand_touches(root, ["app4/plain/page.tsx"]),
            {"app4/plain/page.tsx"})
        self.assertFalse(
            docstate.touches_overlap(["app2/[id]/page.tsx"],
                                     ["app2/i/page.tsx"]))

    def test_checks_command_accepts_both_quoted_forms(self) -> None:
        # the contract prints the skip form backticked, like the command
        self.assertEqual(
            docstate.checks_command("`none — no test runner`"),
            (None, "no test runner"))
        self.assertEqual(
            docstate.checks_command("none — no test runner"),
            (None, "no test runner"))
        self.assertEqual(
            docstate.checks_command("`make test`"), ("make test", None))
        self.assertEqual(docstate.checks_command(None), (None, None))
        self.assertEqual(docstate.checks_command("`nonexistent-runner -q`"),
                         ("nonexistent-runner -q", None))


if __name__ == "__main__":
    unittest.main()
