"""Subprocess tests for scripts/check.py contract validation."""
from __future__ import annotations

import json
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
            + "\nReturns `Promise<string>`; the panel sits in <details>.\n",
            encoding="utf-8",
        )
        res = self._run_check("--contract-only")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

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
