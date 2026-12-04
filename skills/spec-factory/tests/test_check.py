"""Subprocess tests for scripts/check.py contract validation."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import _fixture  # noqa: E402


class TestCheck(unittest.TestCase):
    def setUp(self) -> None:
        self.fx = _fixture.make_repo()

    def tearDown(self) -> None:
        shutil.rmtree(self.fx.root, ignore_errors=True)

    def _run_check(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.fx.scripts / "check.py"),
             str(self.fx.spec_dir), *args],
            cwd=str(self.fx.root),
            capture_output=True, text=True, timeout=60,
        )

    def test_scaffold_passes_with_one_pass_line(self) -> None:
        res = self._run_check()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        lines = res.stdout.strip().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("PASS demo:"), lines[0])

    def test_intent_only_fails_on_needs_clarification(self) -> None:
        intent_path = self.fx.spec_dir / "intent.md"
        intent_path.write_text(
            intent_path.read_text(encoding="utf-8")
            + "\n- Q2: NEEDS CLARIFICATION — pending answer\n",
            encoding="utf-8",
        )
        res = self._run_check("--intent-only")
        self.assertEqual(res.returncode, 1)
        self.assertIn("FAIL intent:", res.stdout)
        self.assertIn("NEEDS CLARIFICATION", res.stdout)

    def test_off_vocabulary_status_fails_naming_header(self) -> None:
        spec_path = self.fx.spec_dir / "spec.md"
        spec_path.write_text(
            spec_path.read_text(encoding="utf-8").replace(
                "**Status**: draft", "**Status**: weeping", 1
            ),
            encoding="utf-8",
        )
        res = self._run_check("--contract-only")
        self.assertEqual(res.returncode, 1)
        self.assertIn("Status", res.stdout)
        self.assertIn("weeping", res.stdout)

    def test_missing_touches_line_fails(self) -> None:
        tasks_path = self.fx.spec_dir / "tasks.md"
        tasks_path.write_text(
            tasks_path.read_text(encoding="utf-8").replace(
                "  Touches: `src/x.py`\n", "", 1
            ),
            encoding="utf-8",
        )
        res = self._run_check("--contract-only")
        self.assertEqual(res.returncode, 1)
        self.assertIn("T001", res.stdout)
        self.assertIn("Touches:", res.stdout)

    def test_generics_and_html_are_not_placeholders(self) -> None:
        tech_path = self.fx.spec_dir / "tech.md"
        tech_path.write_text(
            tech_path.read_text(encoding="utf-8")
            + "\nReturns `Promise<string>`; the panel sits in <details>,"
            " <details open> or <template>, under <title>. Markup like"
            " <br/>, </div>, <p class=\"x\">, <h2> and"
            " <a href=\"https://example.com\"> stays markup; autolinks"
            " like <https://example.com/docs>, <mailto:user@example.com>"
            " and <user@example.com> stay links; a bare <T> is"
            " neither.\n",
            encoding="utf-8",
        )
        res = self._run_check("--contract-only")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_mostly_unfilled_intent_fails_naming_first_survivor(self) -> None:
        raw = (_fixture.TEMPLATES / "intent.md").read_text(encoding="utf-8")
        # Fill only what the old gate could see, so the leftover tokens
        # are exactly the shapes a working gate must report.
        legacy = re.compile(r"(?<!\w)<[a-z][a-z -]{2,}>")
        (self.fx.spec_dir / "intent.md").write_text(
            legacy.sub("x", raw).replace("<version @ sha>",
                                         "1.0 @ abcdef1234"),
            encoding="utf-8",
        )
        res = self._run_check("--intent-only")
        self.assertEqual(res.returncode, 1)
        self.assertIn("a template placeholder survived in intent.md: "
                      "<YYYY-MM-DD>", res.stdout)

    def test_empty_checks_header_fails_as_empty(self) -> None:
        spec_path = self.fx.spec_dir / "spec.md"
        spec_path.write_text(
            spec_path.read_text(encoding="utf-8").replace(
                "**Checks**: `true`", "**Checks**:", 1
            ),
            encoding="utf-8",
        )
        res = self._run_check("--contract-only")
        self.assertEqual(res.returncode, 1)
        self.assertIn("**Checks** header is empty", res.stdout)

    def test_contract_variants_that_pass(self) -> None:
        spec_path = self.fx.spec_dir / "spec.md"
        tasks_path = self.fx.spec_dir / "tasks.md"
        spec_text = spec_path.read_text(encoding="utf-8")
        tasks_text = tasks_path.read_text(encoding="utf-8")
        cases = {
            "surfaces none": (spec_path, spec_text.replace(
                "**Surfaces**: api", "**Surfaces**: none", 1)),
            "surfaces spaced": (spec_path, spec_text.replace(
                "**Surfaces**: api", "**Surfaces**: api ui", 1)),
            "commented task": (tasks_path, tasks_text
                               + "\n<!--\n- T003 old idea\n-->\n"),
        }
        for name, (path, text) in cases.items():
            with self.subTest(name):
                spec_path.write_text(spec_text, encoding="utf-8")
                tasks_path.write_text(tasks_text, encoding="utf-8")
                path.write_text(text, encoding="utf-8")
                res = self._run_check("--contract-only")
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_duplicate_test_case_id_fails(self) -> None:
        tests_path = self.fx.spec_dir / "tests.md"
        tests_path.write_text(
            tests_path.read_text(encoding="utf-8")
            + "\n### TC-001 \u2014 Again\n- **Proves**: FR-001\n"
            "- **Given** a **When** b **Then** c\n- **Proof**: `true`\n",
            encoding="utf-8",
        )
        res = self._run_check("--contract-only")
        self.assertEqual(res.returncode, 1)
        self.assertIn("TC-001 is defined twice", res.stdout)

    def test_lock_that_is_not_an_object_is_reported(self) -> None:
        spec_path = self.fx.spec_dir / "spec.md"
        spec_path.write_text(
            spec_path.read_text(encoding="utf-8").replace(
                "**Status**: draft", "**Status**: approved", 1),
            encoding="utf-8",
        )
        (self.fx.spec_dir / "contract.lock.json").write_text(
            "[]\n", encoding="utf-8")
        res = self._run_check("--contract-only")
        self.assertEqual(res.returncode, 1)
        self.assertNotIn("Traceback", res.stderr)
        self.assertIn("contract.lock.json is not a JSON object", res.stdout)

    def test_tc_proving_nonexistent_requirement_fails(self) -> None:
        tests_path = self.fx.spec_dir / "tests.md"
        tests_path.write_text(
            tests_path.read_text(encoding="utf-8").replace(
                "- **Proves**: NFR-001", "- **Proves**: FR-999", 1
            ),
            encoding="utf-8",
        )
        res = self._run_check("--contract-only")
        self.assertEqual(res.returncode, 1)
        self.assertIn("TC-002", res.stdout)
        self.assertIn("FR-999", res.stdout)

    def test_json_output_ok_and_problems(self) -> None:
        clean = self._run_check("--json")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        data = json.loads(clean.stdout)
        self.assertEqual(data, {"ok": True, "problems": []})

        spec_path = self.fx.spec_dir / "spec.md"
        spec_path.write_text(
            spec_path.read_text(encoding="utf-8").replace(
                "**Status**: draft", "**Status**: weeping", 1
            ),
            encoding="utf-8",
        )
        broken = self._run_check("--json")
        self.assertEqual(broken.returncode, 1)
        bad = json.loads(broken.stdout)
        self.assertFalse(bad["ok"])
        self.assertIsInstance(bad["problems"], list)
        self.assertGreaterEqual(len(bad["problems"]), 1)
        self.assertIn("section", bad["problems"][0])
        self.assertIn("message", bad["problems"][0])


if __name__ == "__main__":
    unittest.main()
