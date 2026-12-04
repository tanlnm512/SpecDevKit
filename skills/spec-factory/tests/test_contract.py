"""Pins the declarative run-contract constants and the generated
station table in SKILL.md against scripts/contract.py."""
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import contract  # noqa: E402

BEGIN_SENTINEL = (
    "<!-- BEGIN generated: station-table "
    "(scripts/contract.py --render station-table) -->"
)
END_SENTINEL = "<!-- END generated: station-table -->"
EXPECTED_STATIONS = ("discover", "spec", "build", "review", "validate")
EXPECTED_HEADER = "| Station | State | Condition (all read from disk) |"


class ContractTests(unittest.TestCase):
    def test_contract_constants(self):
        self.assertEqual(contract.STATIONS, EXPECTED_STATIONS)
        self.assertEqual(contract.MAX_ATTEMPTS, 3)
        self.assertEqual(contract.WAVE_WIDTH, 5)
        self.assertEqual(contract.REVIEWERS, ("code", "security", "ux", "ui"))
        self.assertEqual(
            contract.REVIEW_VERDICTS,
            ("incomplete", "clean", "rework", "stuck", "exhausted"),
        )
        self.assertEqual(
            contract.VALIDATE_VERDICTS, ("APPROVE", "ESCALATE_HUMAN", "REWORK")
        )
        self.assertEqual(
            contract.DIGEST_ROLES,
            (
                "researcher",
                "spec-writer",
                "test-writer",
                "builder",
                "reviewer",
                "validator",
            ),
        )
        self.assertFalse(hasattr(contract, "HUMAN_GATES"))

    def test_render_station_table_shape_and_cli_match(self):
        rendered = contract.render_station_table()
        lines = rendered.splitlines()
        self.assertEqual(lines[0], BEGIN_SENTINEL)
        self.assertEqual(lines[-1], END_SENTINEL)
        self.assertIn(EXPECTED_HEADER, lines)
        for station in EXPECTED_STATIONS:
            with self.subTest(station=station):
                self.assertIn(f"| `{station}` |", rendered)

        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "contract.py"),
             "--render", "station-table"],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout, rendered + "\n")

    def test_skill_dir_prints_one_line_under_cdpath(self):
        proc = subprocess.run(
            ["bash", "scripts/skill-dir.sh"], cwd=str(SKILL),
            env={"PATH": "/usr/bin:/bin", "HOME": str(SKILL),
                 "CDPATH": str(SKILL)},
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, f"{SKILL}\n")

    def test_skill_md_station_table_matches_engine(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        start = text.find(BEGIN_SENTINEL)
        self.assertNotEqual(start, -1, "SKILL.md missing BEGIN sentinel")
        end = text.find(END_SENTINEL, start)
        self.assertNotEqual(end, -1, "SKILL.md missing END sentinel")
        committed = text[start:end + len(END_SENTINEL)]
        self.assertEqual(committed, contract.render_station_table())


if __name__ == "__main__":
    unittest.main(verbosity=2)
