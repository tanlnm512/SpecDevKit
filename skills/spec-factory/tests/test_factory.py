"""End-to-end subprocess tests for scripts/factory.py covering the full
station walk, review rework/stuck/exhausted, gates & rulings, ledger
tamper refusal, payloads, and non-git diff handling."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import _fixture  # noqa: E402

VALIDATOR_REWORK = (
    "tools: Read, Grep, Glob\n"
    "digest: verdict REWORK \u00b7 gates 4/4 green \u00b7 blocks 0 "
    "\u00b7 deviations 0 \u00b7 reasons open a fix round\n"
)


def _task_line(spec_dir: Path, tid: str) -> str:
    in_comment = False
    for line in (spec_dir / "tasks.md").read_text(encoding="utf-8").splitlines():
        if in_comment:
            in_comment = "-->" not in line
            continue
        if line.lstrip().startswith("<!--"):
            in_comment = "-->" not in line
            continue
        if line.startswith(f"- [ ] {tid}") or line.startswith(f"- [x] {tid}"):
            return line
    raise AssertionError(f"task line for {tid} not found")


def _snapshot(spec_dir: Path) -> dict[str, bytes]:
    return {
        p.relative_to(spec_dir).as_posix(): p.read_bytes()
        for p in sorted(spec_dir.rglob("*"))
        if p.is_file()
    }


def _approve_spec(spec_dir: Path) -> None:
    spec_path = spec_dir / "spec.md"
    spec_path.write_text(
        spec_path.read_text(encoding="utf-8").replace(
            "**Status**: draft", "**Status**: approved", 1
        ),
        encoding="utf-8",
    )


class TestFactory(unittest.TestCase):
    def setUp(self) -> None:
        self._cleanup: list[Path] = []

    def tearDown(self) -> None:
        for path in self._cleanup:
            shutil.rmtree(path, ignore_errors=True)

    def _make_repo(self) -> _fixture.RepoFixture:
        fx = _fixture.make_repo()
        self._cleanup.append(fx.root)
        return fx

    def test_end_to_end_walk(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)

        # 1. Initial scaffold state and next
        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = res.stdout.strip().splitlines()
        self.assertIn("discover: done \u2014 intent complete", lines)
        self.assertTrue(
            any(
                line.startswith("spec: AWAITING HUMAN (confirm spec) \u2014 ")
                for line in lines
            ),
            lines,
        )
        self.assertIn("build: blocked \u2014 waiting on spec", lines)

        res = _fixture.run(["next", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(
            res.stdout.strip().startswith(
                "NEXT: spec \u2014 AWAITING HUMAN (confirm spec) \u2014 "
            ),
            res.stdout,
        )

        # 2. Lock refused while draft, succeeds once approved, refuses duplicate
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 4)
        _approve_spec(fx.spec_dir)
        res = _fixture.run(["lock", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 4)
        res = _fixture.run(["lock", spec, "--relock"], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = res.stdout.strip().splitlines()
        self.assertIn(
            "spec: done \u2014 Status: approved and lock verified", lines
        )
        self.assertIn("build: READY \u2014 1 task(s) ready: T001", lines)

        # 3. Wave plan, claim, malformed digest refusal, and task completion
        res = _fixture.run(["wave", "plan", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            res.stdout.strip().splitlines(),
            ["T001", "deferred: T002 (after T001)"],
        )

        res = _fixture.run(["wave", "claim", spec, "--task", "T001"], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("(in-progress)", _task_line(fx.spec_dir, "T001"))

        tasks_before = (fx.spec_dir / "tasks.md").read_bytes()
        bad_digest = _fixture.digest_file("tools: Read\nhello there\n")
        res = _fixture.run(
            ["wave", "done", spec, "--task", "T001",
             "--digest", str(bad_digest)],
            fx.root,
        )
        self.assertEqual(res.returncode, 1)
        self.assertEqual((fx.spec_dir / "tasks.md").read_bytes(), tasks_before)

        b1 = _fixture.digest_file(_fixture.BUILDER_T1)
        res = _fixture.run(
            ["wave", "done", spec, "--task", "T001", "--digest", str(b1)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("(implemented)", _task_line(fx.spec_dir, "T001"))

        res = _fixture.run(["wave", "claim", spec, "--task", "T002"], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        b2 = _fixture.digest_file(_fixture.BUILDER_T2)
        res = _fixture.run(
            ["wave", "done", spec, "--task", "T002", "--digest", str(b2)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("(implemented)", _task_line(fx.spec_dir, "T002"))

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = res.stdout.strip().splitlines()
        self.assertIn("build: done \u2014 all tasks implemented", lines)
        self.assertIn("review: READY \u2014 no review recorded", lines)

        # 4. Review diff excludes specs/demo/ and review plan selects panel
        (fx.root / "src" / "x.py").write_text(
            "def a():\n    return 1\n", encoding="utf-8"
        )
        res = _fixture.run(["review", "diff", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        paths = (
            (fx.spec_dir / "runs" / "review" / "paths.txt")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        self.assertIn("src/x.py", paths)
        self.assertFalse(
            any(p == "specs/demo" or p.startswith("specs/demo/") for p in paths),
            paths,
        )

        res = _fixture.run(["review", "plan", spec, "--explain"], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            res.stdout.strip().splitlines(),
            [
                "code \u2014 always",
                "security \u2014 surface: api",
                "ux \u2014 surface: api",
            ],
        )

        # 5. Review record attempt 1 with BLOCK -> verdict rework
        f_block = _fixture.digest_file(_fixture.REVIEW_BLOCK)
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "1",
             "--reviewer", "code", "--digest", str(f_block)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(
            res.stdout.strip(),
            "recorded code attempt 1: BLOCK 1 WARN 0 NIT 0",
        )

        f_sec = _fixture.digest_file(_fixture.SECURITY_CLEAN)
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "1",
             "--reviewer", "security", "--digest", str(f_sec)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(["review", "verdict", spec], fx.root)
        self.assertEqual(res.returncode, 1)
        self.assertEqual(res.stdout.strip(), "incomplete")
        res = _fixture.run(["state", spec], fx.root)
        self.assertIn("review: READY \u2014 attempt 1: no digest from ux",
                      res.stdout.strip().splitlines())

        f_ux = _fixture.digest_file(_fixture.UX_CLEAN)
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "1",
             "--reviewer", "ux", "--digest", str(f_ux)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        review = json.loads(
            (fx.spec_dir / "runs" / "review.json").read_text(encoding="utf-8"))
        finding = review["attempts"][0]["reviewers"]["code"]["findings"][0]
        self.assertEqual(finding["status"], "open")
        self.assertEqual(
            finding["signature"],
            hashlib.sha256(b"src/x.py:CODE-01").hexdigest()[:16],
        )

        res = _fixture.run(["review", "verdict", spec], fx.root)
        self.assertEqual(res.returncode, 1)
        self.assertEqual(res.stdout.strip(), "rework")

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(
            "review: READY \u2014 1 open BLOCK(s) in round 1 \u2014 "
            "run review rework --attempt 1",
            res.stdout.strip().splitlines(),
        )

        # 6. Rework opens fix round 1/3 on T001 and builder closes it
        res = _fixture.run(
            ["review", "rework", spec, "--attempt", "1"], fx.root
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout.strip(), "opened fix round 1/3 on: T001")
        self.assertIn("(fix 1/3)", _task_line(fx.spec_dir, "T001"))

        review_json = json.loads(
            (fx.spec_dir / "runs" / "review.json").read_text(encoding="utf-8")
        )
        att1 = next(a for a in review_json["attempts"] if a["attempt"] == 1)
        self.assertTrue(att1.get("rework"))

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(
            "review: blocked \u2014 waiting on build",
            res.stdout.strip().splitlines(),
        )

        res = _fixture.run(["wave", "claim", spec, "--task", "T001"], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        res = _fixture.run(
            ["wave", "done", spec, "--task", "T001",
             "--digest", str(b1), "--round", "1"],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("(fix 1/3) (fixed 1/3)", _task_line(fx.spec_dir, "T001"))

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(
            "review: READY \u2014 round 1 sent back and built \u2014 "
            "ready for review attempt 2",
            res.stdout.strip().splitlines(),
        )

        # 7. Attempt 2 clean -> review done, validate READY
        f_clean = _fixture.digest_file(_fixture.REVIEW_CLEAN)
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "2",
             "--reviewer", "code", "--digest", str(f_clean)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "2",
             "--reviewer", "security", "--digest", str(f_sec)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "2",
             "--reviewer", "ux", "--digest", str(f_ux)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(["review", "verdict", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout.strip(), "clean")

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = res.stdout.strip().splitlines()
        self.assertIn(
            "review: done \u2014 attempt 2: 0 open BLOCK findings", lines
        )
        self.assertIn(
            "validate: READY \u2014 no validator verdict recorded", lines
        )

        # 8. Gates green + validator APPROVE -> AWAITING HUMAN (commit)
        res = _fixture.run(["gate", "run", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        gate_lines = res.stdout.strip().splitlines()
        self.assertEqual(len(gate_lines), 4, gate_lines)
        self.assertTrue(gate_lines[0].startswith("contract: PASS"), gate_lines)
        self.assertTrue(gate_lines[1].startswith("lock: PASS"), gate_lines)
        self.assertTrue(gate_lines[2].startswith("checks: PASS"), gate_lines)
        self.assertTrue(gate_lines[3].startswith("proofs: PASS"), gate_lines)

        f_val = _fixture.digest_file(_fixture.VALIDATOR)
        res = _fixture.run(
            ["validate", "record", spec, "--digest", str(f_val)], fx.root
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(
            "validate: AWAITING HUMAN (commit) \u2014 "
            "validator approved and gates green",
            res.stdout.strip().splitlines(),
        )
        res = _fixture.run(["next", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(
            res.stdout.strip().startswith(
                "NEXT: validate \u2014 AWAITING HUMAN (commit) \u2014 "
            ),
            res.stdout,
        )

        # 9. Ledger verify OK, then tamper row 3 -> BROKEN & writes refused
        res = _fixture.run(["ledger", "verify", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout.strip(), "OK")

        ledger_path = fx.spec_dir / "runs" / "ledger.jsonl"
        raw_lines = ledger_path.read_text(encoding="utf-8").splitlines()
        row3 = json.loads(raw_lines[2])
        row3["data"]["task"] = "T009"
        raw_lines[2] = json.dumps(row3, sort_keys=True, separators=(",", ":"))
        ledger_path.write_text("\n".join(raw_lines) + "\n", encoding="utf-8")

        res = _fixture.run(["ledger", "verify", spec], fx.root)
        self.assertEqual(res.returncode, 1)
        self.assertIn("BROKEN: row 3", res.stdout)
        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 1, res.stdout)

        before = _snapshot(fx.spec_dir)
        res = _fixture.run(
            ["wave", "reopen", spec, "--task", "T001"], fx.root
        )
        self.assertEqual(res.returncode, 1)
        self.assertEqual(_snapshot(fx.spec_dir), before)

    def test_payload_model_step_and_digest_file(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)

        res2 = _fixture.run(
            ["payload", spec, "--role", "factory-builder",
             "--task", "T001", "--attempt", "2"],
            fx.root,
        )
        self.assertEqual(res2.returncode, 0, res2.stderr)
        lines2 = res2.stdout.strip().splitlines()
        self.assertEqual(lines2[0], "- Model step: standard")
        self.assertEqual(lines2[1], "- Reasoning effort: high")
        digest_lines = [
            line for line in lines2 if line.startswith("- Digest file:")
        ]
        self.assertEqual(len(digest_lines), 1, lines2)
        self.assertTrue(
            digest_lines[0].endswith("runs/digests/builder-T001-a2.md"),
            digest_lines[0],
        )

        res3 = _fixture.run(
            ["payload", spec, "--role", "factory-builder",
             "--task", "T001", "--attempt", "3"],
            fx.root,
        )
        self.assertEqual(res3.returncode, 0, res3.stderr)
        self.assertEqual(
            res3.stdout.strip().splitlines()[0], "- Model step: step-up"
        )

        res_val = _fixture.run(
            ["payload", spec, "--role", "factory-validator"], fx.root
        )
        self.assertEqual(res_val.returncode, 0, res_val.stderr)
        self.assertNotIn("Digest file:", res_val.stdout)

    def test_builder_payload_embeds_fix_round_evidence(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)

        res = _fixture.run(
            ["payload", spec, "--role", "factory-builder", "--task", "T001"],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("Fix-round evidence", res.stdout)

        notes = fx.spec_dir / "notes" / "T001.md"
        notes.parent.mkdir(parents=True, exist_ok=True)
        notes.write_text(
            "## Fix-round evidence\n\n"
            "F-code-01 \u00b7 BLOCK \u00b7 src/x.py:1 \u00b7 CODE-01 "
            "\u00b7 function is empty\n",
            encoding="utf-8",
        )

        res = _fixture.run(
            ["payload", spec, "--role", "factory-builder", "--task", "T001"],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = res.stdout.rstrip("\n").splitlines()
        idx = lines.index("### Fix-round evidence (notes/T001.md)")
        self.assertEqual(
            lines[idx + 1:],
            [
                "## Fix-round evidence",
                "",
                "F-code-01 \u00b7 BLOCK \u00b7 src/x.py:1 \u00b7 CODE-01 "
                "\u00b7 function is empty",
            ],
        )

    def test_validator_payload_names_the_skipped_diff(self) -> None:
        fx = self._make_repo()
        plain = Path(tempfile.mkdtemp(prefix="spec-factory-nogit-"))
        self._cleanup.append(plain)
        plain_spec = plain / "demo"
        shutil.copytree(fx.spec_dir, plain_spec)

        res = _fixture.run(
            ["payload", str(plain_spec), "--role", "factory-validator"],
            plain,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = res.stdout.strip().splitlines()
        self.assertTrue(
            any(line.startswith("- Diff: SKIPPED") for line in lines),
            res.stdout,
        )
        self.assertIn("- Touches: src/auth/login.py, src/x.py", lines)

        _approve_spec(fx.spec_dir)
        spec = str(fx.spec_dir)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)
        res = _fixture.run(["review", "diff", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(
            ["payload", spec, "--role", "factory-validator"], fx.root
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("- Diff: ", res.stdout)
        self.assertIn("- Paths: ", res.stdout)
        self.assertNotIn("SKIPPED", res.stdout)

    def _record_clean_panel(self, fx, attempt: int) -> None:
        for lens, text in (("security", _fixture.SECURITY_CLEAN),
                           ("ux", _fixture.UX_CLEAN)):
            res = _fixture.run(
                ["review", "record", str(fx.spec_dir), "--attempt",
                 str(attempt), "--reviewer", lens,
                 "--digest", str(_fixture.digest_file(text))],
                fx.root,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_review_stuck_and_exhausted(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        _approve_spec(fx.spec_dir)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)

        b1 = _fixture.digest_file(_fixture.BUILDER_T1)
        b2 = _fixture.digest_file(_fixture.BUILDER_T2)
        for tid, digest in (("T001", b1), ("T002", b2)):
            self.assertEqual(
                _fixture.run(
                    ["wave", "claim", spec, "--task", tid], fx.root
                ).returncode,
                0,
            )
            self.assertEqual(
                _fixture.run(
                    ["wave", "done", spec, "--task", tid,
                     "--digest", str(digest)],
                    fx.root,
                ).returncode,
                0,
            )

        f_block = _fixture.digest_file(_fixture.REVIEW_BLOCK)
        self.assertEqual(
            _fixture.run(
                ["review", "record", spec, "--attempt", "1",
                 "--reviewer", "code", "--digest", str(f_block)],
                fx.root,
            ).returncode,
            0,
        )
        self._record_clean_panel(fx, 1)
        self.assertEqual(
            _fixture.run(
                ["review", "rework", spec, "--attempt", "1"], fx.root
            ).returncode,
            0,
        )
        self.assertEqual(
            _fixture.run(
                ["wave", "claim", spec, "--task", "T001"], fx.root
            ).returncode,
            0,
        )
        self.assertEqual(
            _fixture.run(
                ["wave", "done", spec, "--task", "T001",
                 "--digest", str(b1), "--round", "1"],
                fx.root,
            ).returncode,
            0,
        )

        # Same BLOCK signature in attempt 2 -> stuck
        self.assertEqual(
            _fixture.run(
                ["review", "record", spec, "--attempt", "2",
                 "--reviewer", "code", "--digest", str(f_block)],
                fx.root,
            ).returncode,
            0,
        )
        self._record_clean_panel(fx, 2)
        res = _fixture.run(["review", "verdict", spec], fx.root)
        self.assertEqual(res.returncode, 1)
        self.assertEqual(res.stdout.strip(), "stuck")

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(
            any(
                line.startswith("review: AWAITING HUMAN (review stuck)")
                for line in res.stdout.strip().splitlines()
            ),
            res.stdout,
        )

        # Open fix round 2 and record a distinct BLOCK at attempt 3 -> exhausted
        self.assertEqual(
            _fixture.run(
                ["review", "rework", spec, "--attempt", "2"], fx.root
            ).returncode,
            0,
        )
        self.assertEqual(
            _fixture.run(
                ["wave", "claim", spec, "--task", "T001"], fx.root
            ).returncode,
            0,
        )
        self.assertEqual(
            _fixture.run(
                ["wave", "done", spec, "--task", "T001",
                 "--digest", str(b1), "--round", "2"],
                fx.root,
            ).returncode,
            0,
        )
        f_block_a3 = _fixture.digest_file(
            "tools: Read, Grep, Glob\n"
            "digest: lens code \u00b7 BLOCK 1 \u00b7 WARN 0 \u00b7 NIT 0\n"
            "F-code-01 \u00b7 BLOCK \u00b7 src/x.py:1 \u00b7 CODE-02 "
            "\u00b7 remaining defect\n"
        )
        self.assertEqual(
            _fixture.run(
                ["review", "record", spec, "--attempt", "3",
                 "--reviewer", "code", "--digest", str(f_block_a3)],
                fx.root,
            ).returncode,
            0,
        )
        self._record_clean_panel(fx, 3)
        res = _fixture.run(["review", "verdict", spec], fx.root)
        self.assertEqual(res.returncode, 1)
        self.assertEqual(res.stdout.strip(), "exhausted")

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(
            any(
                line.startswith("review: AWAITING HUMAN (review exhausted)")
                for line in res.stdout.strip().splitlines()
            ),
            res.stdout,
        )

    def test_validator_rework_then_block_opens_a_new_fix_round(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        _approve_spec(fx.spec_dir)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)

        b1 = _fixture.digest_file(_fixture.BUILDER_T1)
        b2 = _fixture.digest_file(_fixture.BUILDER_T2)
        for tid, digest in (("T001", b1), ("T002", b2)):
            self.assertEqual(
                _fixture.run(
                    ["wave", "claim", spec, "--task", tid], fx.root
                ).returncode,
                0,
            )
            self.assertEqual(
                _fixture.run(
                    ["wave", "done", spec, "--task", tid,
                     "--digest", str(digest)],
                    fx.root,
                ).returncode,
                0,
            )

        for lens, text in (("code", _fixture.REVIEW_CLEAN),
                           ("security", _fixture.SECURITY_CLEAN),
                           ("ux", _fixture.UX_CLEAN)):
            res = _fixture.run(
                ["review", "record", spec, "--attempt", "1",
                 "--reviewer", lens,
                 "--digest", str(_fixture.digest_file(text))],
                fx.root,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(
            _fixture.run(["review", "verdict", spec], fx.root).stdout.strip(),
            "clean",
        )
        res = _fixture.run(["gate", "run", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(
            ["validate", "record", spec,
             "--digest", str(_fixture.digest_file(VALIDATOR_REWORK))],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(["next", spec], fx.root)
        self.assertIn("review rework --attempt 2", res.stdout)

        res = _fixture.run(
            ["review", "rework", spec, "--attempt", "2"], fx.root
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(
            res.stdout.strip(), "opened fix round 2/3 on: T001, T002"
        )
        for tid, digest in (("T001", b1), ("T002", b2)):
            self.assertEqual(
                _fixture.run(
                    ["wave", "claim", spec, "--task", tid], fx.root
                ).returncode,
                0,
            )
            self.assertEqual(
                _fixture.run(
                    ["wave", "done", spec, "--task", tid,
                     "--digest", str(digest), "--round", "2"],
                    fx.root,
                ).returncode,
                0,
            )

        f_block = _fixture.digest_file(_fixture.REVIEW_BLOCK)
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "2",
             "--reviewer", "code", "--digest", str(f_block)],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self._record_clean_panel(fx, 2)
        res = _fixture.run(["review", "verdict", spec], fx.root)
        self.assertEqual((res.returncode, res.stdout.strip()), (1, "rework"))

        t002_before = _task_line(fx.spec_dir, "T002")
        res = _fixture.run(
            ["review", "rework", spec, "--attempt", "2"], fx.root
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout.strip(), "opened fix round 3/3 on: T001")
        t1 = _task_line(fx.spec_dir, "T001")
        self.assertIn("(fix 2/3) (fixed 2/3) (fix 3/3)", t1)
        self.assertNotIn("(fixed 3/3)", t1)
        self.assertEqual(_task_line(fx.spec_dir, "T002"), t002_before)

        res = _fixture.run(["wave", "plan", spec], fx.root)
        self.assertEqual(res.stdout.strip().splitlines(), ["T001"])
        res = _fixture.run(["next", spec], fx.root)
        self.assertTrue(
            res.stdout.startswith("NEXT: build \u2014 READY"), res.stdout
        )

        self.assertEqual(
            _fixture.run(
                ["wave", "claim", spec, "--task", "T001"], fx.root
            ).returncode,
            0,
        )
        res = _fixture.run(
            ["wave", "done", spec, "--task", "T001",
             "--digest", str(b1), "--round", "3"],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("(fixed 3/3)", _task_line(fx.spec_dir, "T001"))
        res = _fixture.run(["next", spec], fx.root)
        self.assertTrue(
            res.stdout.startswith("NEXT: review \u2014 READY"), res.stdout
        )

    def test_review_rework_refuses_when_it_would_open_nothing(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        _approve_spec(fx.spec_dir)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)

        for tid, text in (("T001", _fixture.BUILDER_T1),
                          ("T002", _fixture.BUILDER_T2)):
            self.assertEqual(
                _fixture.run(
                    ["wave", "claim", spec, "--task", tid], fx.root
                ).returncode,
                0,
            )
            self.assertEqual(
                _fixture.run(
                    ["wave", "done", spec, "--task", tid,
                     "--digest", str(_fixture.digest_file(text))],
                    fx.root,
                ).returncode,
                0,
            )
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "1",
             "--reviewer", "code",
             "--digest", str(_fixture.digest_file(_fixture.REVIEW_BLOCK))],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(
            ["review", "rework", spec, "--attempt", "1"], fx.root
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout.strip(), "opened fix round 1/3 on: T001")

        before = _snapshot(fx.spec_dir)
        res = _fixture.run(
            ["review", "rework", spec, "--attempt", "1"], fx.root
        )
        self.assertEqual(res.returncode, 4, res.stdout + res.stderr)
        self.assertIn("already open", res.stderr)
        self.assertEqual(_snapshot(fx.spec_dir), before)

        tasks_path = fx.spec_dir / "tasks.md"
        raw = tasks_path.read_text(encoding="utf-8")
        for tid in ("T001", "T002"):
            line = _task_line(fx.spec_dir, tid)
            body = line[len("- [ ] "):]
            raw = raw.replace(line, f"- [ ] ~~{body}~~ (D-001)", 1)
        tasks_path.write_text(raw, encoding="utf-8")

        before = _snapshot(fx.spec_dir)
        res = _fixture.run(
            ["review", "rework", spec, "--attempt", "1"], fx.root
        )
        self.assertEqual(res.returncode, 4, res.stdout + res.stderr)
        self.assertIn("no unstruck task", res.stderr)
        self.assertEqual(_snapshot(fx.spec_dir), before)

    def test_review_rework_refuses_while_a_target_still_builds_the_round(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        _approve_spec(fx.spec_dir)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)

        b1 = _fixture.digest_file(_fixture.BUILDER_T1)
        b2 = _fixture.digest_file(_fixture.BUILDER_T2)
        for tid, digest in (("T001", b1), ("T002", b2)):
            self.assertEqual(
                _fixture.run(
                    ["wave", "claim", spec, "--task", tid], fx.root
                ).returncode,
                0,
            )
            self.assertEqual(
                _fixture.run(
                    ["wave", "done", spec, "--task", tid,
                     "--digest", str(digest)],
                    fx.root,
                ).returncode,
                0,
            )

        for lens, text in (("code", _fixture.REVIEW_CLEAN),
                           ("security", _fixture.SECURITY_CLEAN),
                           ("ux", _fixture.UX_CLEAN)):
            res = _fixture.run(
                ["review", "record", spec, "--attempt", "1",
                 "--reviewer", lens,
                 "--digest", str(_fixture.digest_file(text))],
                fx.root,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(["gate", "run", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(
            ["validate", "record", spec,
             "--digest", str(_fixture.digest_file(VALIDATOR_REWORK))],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(
            ["review", "rework", spec, "--attempt", "2"], fx.root
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(
            res.stdout.strip(), "opened fix round 2/3 on: T001, T002"
        )

        self.assertEqual(
            _fixture.run(
                ["wave", "claim", spec, "--task", "T001"], fx.root
            ).returncode,
            0,
        )
        res = _fixture.run(
            ["wave", "done", spec, "--task", "T001",
             "--digest", str(b1), "--round", "2"],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("(fix 2/3) (fixed 2/3)", _task_line(fx.spec_dir, "T001"))
        t2 = _task_line(fx.spec_dir, "T002")
        self.assertIn("(fix 2/3)", t2)
        self.assertNotIn("(fixed 2/3)", t2)

        before = _snapshot(fx.spec_dir)
        res = _fixture.run(
            ["review", "rework", spec, "--attempt", "2"], fx.root
        )
        self.assertEqual(res.returncode, 4, res.stdout + res.stderr)
        self.assertIn("already open on: T002", res.stderr)
        self.assertNotIn("T001", res.stderr)
        self.assertEqual(_snapshot(fx.spec_dir), before)

    def test_gate_rule_clears_skipped_checks(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        spec_path = fx.spec_dir / "spec.md"
        text = spec_path.read_text(encoding="utf-8")
        text = text.replace("**Status**: draft", "**Status**: approved", 1)
        text = text.replace(
            "**Checks**: `true`",
            "**Checks**: none \u2014 no test runner",
            1,
        )
        spec_path.write_text(text, encoding="utf-8")
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)

        res = _fixture.run(
            ["gate", "rule", spec, "--gate", "checks", "--ruling", "early"],
            fx.root,
        )
        self.assertEqual(res.returncode, 4, res.stdout + res.stderr)

        res = _fixture.run(["gate", "run", spec], fx.root)
        self.assertEqual(res.returncode, 1)
        self.assertTrue(
            any(
                line.startswith("checks: SKIPPED")
                for line in res.stdout.strip().splitlines()
            ),
            res.stdout,
        )

        res = _fixture.run(
            ["gate", "rule", spec, "--gate", "checks",
             "--ruling", "owner accepted"],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(["gate", "run", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue(
            any(
                line.startswith("checks: RULED")
                for line in res.stdout.strip().splitlines()
            ),
            res.stdout,
        )

        # Build work after a run leaves no current run to rule on.
        res = _fixture.run(["wave", "claim", spec, "--task", "T001"], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(
            ["gate", "rule", spec, "--gate", "checks",
             "--ruling", "owner accepted"],
            fx.root,
        )
        self.assertEqual(res.returncode, 4, res.stdout + res.stderr)

        # A ruling covers only the skip reason it was given for.
        spec_path.write_text(
            spec_path.read_text(encoding="utf-8").replace(
                "none \u2014 no test runner", "none \u2014 runner offline", 1),
            encoding="utf-8",
        )
        res = _fixture.run(["lock", spec, "--relock"], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(["gate", "run", spec], fx.root)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("checks: SKIPPED \u2014 none \u2014 runner offline",
                      res.stdout.strip().splitlines())

    def _set_tasks(self, fx, t1_touches: str, t2_touches: str) -> None:
        tasks_path = fx.spec_dir / "tasks.md"
        text = tasks_path.read_text(encoding="utf-8")
        text = text.replace(" (after T001)", "", 1)
        text = text.replace("  Touches: `src/x.py`\n",
                            f"  Touches: `{t1_touches}`\n", 1)
        text = text.replace("  Touches: `src/auth/login.py`\n",
                            f"  Touches: `{t2_touches}`\n", 1)
        tasks_path.write_text(text, encoding="utf-8")

    def test_wave_plan_defers_tasks_that_can_share_a_file(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        original = (fx.spec_dir / "tasks.md").read_text(encoding="utf-8")
        cases = [
            ("src/new/a.py", "src/new/*.py", True),
            ("src/new/", "src/new/a.py", True),
            ("app/[id]/page.tsx", "app/[id]/page.tsx", True),
            ("src/new/*.py", "src/new/*.py", True),
            ("src/new", "src/*/a.py", True),
            ("**/*.py", "src/new/a.py", True),
            ("src/x.py", "src/auth/*.py", False),
            ("app/[id]/page.tsx", "app/[slug]/page.tsx", False),
            ("*.md", "docs/a.md", False),
            ("docs/*.md", "src/*.py", False),
        ]
        for t1, t2, overlaps in cases:
            with self.subTest(t1=t1, t2=t2):
                (fx.spec_dir / "tasks.md").write_text(
                    original, encoding="utf-8")
                self._set_tasks(fx, t1, t2)
                res = _fixture.run(["wave", "plan", spec], fx.root)
                self.assertEqual(res.returncode, 0, res.stderr)
                expected = (["T001", "deferred: T002 (overlaps T001)"]
                            if overlaps else ["T001", "T002"])
                self.assertEqual(res.stdout.strip().splitlines(), expected)

    def test_wave_plan_defers_overlap_with_running_task(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        _approve_spec(fx.spec_dir)
        self._set_tasks(fx, "src/x.py", "src/x.py")
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)
        res = _fixture.run(["wave", "claim", spec, "--task", "T001"], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(["wave", "plan", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout.strip().splitlines(),
                         ["deferred: T002 (overlaps T001)"])

    def _locked(self) -> tuple[_fixture.RepoFixture, str]:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        _approve_spec(fx.spec_dir)
        res = _fixture.run(["lock", spec], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        return fx, spec

    @unittest.skipUnless(os.name == "posix", "holds the lock with flock")
    def test_writes_wait_for_a_held_write_lock_only(self) -> None:
        import fcntl
        fx, spec = self._locked()
        lock = fx.spec_dir / "runs" / ".write.lock"
        dead = subprocess.run([sys.executable, "-c",
                               "import os; print(os.getpid())"],
                              capture_output=True, text=True, check=True)
        dead_pid = dead.stdout.strip()

        # A held lock blocks writers even when its file names a dead pid.
        with open(lock, "w", encoding="utf-8") as held:
            held.write(dead_pid)
            held.flush()
            fcntl.flock(held, fcntl.LOCK_EX)
            proc = subprocess.Popen(
                [sys.executable, str(_fixture.SCRIPTS / "factory.py"),
                 "wave", "claim", spec, "--task", "T001"],
                cwd=str(fx.root), stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True)
            time.sleep(2)
            self.assertIsNone(proc.poll(), "claim ran while the lock was held")
        _out, err = proc.communicate(timeout=30)
        self.assertEqual(proc.returncode, 0, err)

        # A file left behind by a dead or half-started writer blocks nothing.
        digest = str(_fixture.digest_file(_fixture.BUILDER_T1))
        for leftover, verb in (
                (dead_pid, ["wave", "done", spec, "--task", "T001",
                            "--digest", digest]),
                ("", ["wave", "claim", spec, "--task", "T002"])):
            with self.subTest(leftover=leftover):
                lock.write_text(leftover, encoding="utf-8")
                res = _fixture.run(verb, fx.root)
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    @unittest.skipUnless(os.name == "posix" and os.geteuid() != 0,
                         "needs a file mode the writer cannot override")
    def test_write_lock_on_a_read_only_lock_file(self) -> None:
        fx, spec = self._locked()
        lock = fx.spec_dir / "runs" / ".write.lock"
        lock.write_text("", encoding="utf-8")
        lock.chmod(0o444)
        res = _fixture.run(["wave", "claim", spec, "--task", "T001"], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_records_edited_outside_the_engine_stop_the_line(self) -> None:
        fx, spec = self._locked()
        ledger = fx.spec_dir / "runs" / "ledger.jsonl"
        saved = ledger.read_bytes()
        ledger.unlink()
        res = _fixture.run(["ledger", "verify", spec], fx.root)
        self.assertEqual(res.returncode, 1, res.stdout)
        self.assertIn("contract.lock.json", res.stdout)
        ledger.write_bytes(saved)

        res = _fixture.run(
            ["review", "record", spec, "--attempt", "1", "--reviewer", "code",
             "--digest", str(_fixture.digest_file(_fixture.REVIEW_BLOCK))],
            fx.root,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        review_path = fx.spec_dir / "runs" / "review.json"
        edited = review_path.read_text(encoding="utf-8").replace(
            '"status": "open"', '"status": "rejected"')
        review_path.write_text(edited, encoding="utf-8")

        res = _fixture.run(["state", spec], fx.root)
        self.assertEqual(res.returncode, 1, res.stdout)
        res = _fixture.run(
            ["review", "record", spec, "--attempt", "1", "--reviewer", "code",
             "--digest", str(_fixture.digest_file(_fixture.REVIEW_CLEAN))],
            fx.root,
        )
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertEqual(review_path.read_text(encoding="utf-8"), edited)

    def test_review_diff_fails_when_git_fails(self) -> None:
        fx, spec = self._locked()
        (fx.root / ".git" / "index").write_bytes(b"not an index")
        res = _fixture.run(["review", "diff", spec], fx.root)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("git diff failed", res.stderr)

    def test_marker_writes_keep_crlf_line_endings(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        tasks_path = fx.spec_dir / "tasks.md"
        tasks_path.write_bytes(
            tasks_path.read_bytes().replace(b"\n", b"\r\n"))
        _approve_spec(fx.spec_dir)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)
        res = _fixture.run(["wave", "claim", spec, "--task", "T001"], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        raw = tasks_path.read_bytes()
        self.assertIn(b"(in-progress)", raw)
        self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"))

    def test_gate_run_survives_non_utf8_command_output(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        spec_path = fx.spec_dir / "spec.md"
        text = spec_path.read_text(encoding="utf-8")
        text = text.replace("**Status**: draft", "**Status**: approved", 1)
        text = text.replace(
            "**Checks**: `true`",
            "**Checks**: `printf \"caf\\351\"`",
            1,
        )
        spec_path.write_text(text, encoding="utf-8")
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)

        ledger = fx.spec_dir / "runs" / "ledger.jsonl"
        rows_before = len(ledger.read_text(encoding="utf-8").splitlines())
        res = _fixture.run(["gate", "run", spec], fx.root)
        self.assertNotIn("Traceback", res.stdout + res.stderr)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue(
            any(
                line.startswith("checks: PASS")
                for line in res.stdout.strip().splitlines()
            ),
            res.stdout,
        )
        self.assertEqual(
            len(ledger.read_text(encoding="utf-8").splitlines()),
            rows_before + 1,
        )

    def test_review_diff_survives_non_utf8_bytes(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        _approve_spec(fx.spec_dir)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)
        with (fx.root / "src" / "x.py").open("ab") as fh:
            fh.write(b"# caf\xe9\n")

        res = _fixture.run(["state", spec], fx.root)
        self.assertNotIn("Traceback", res.stdout + res.stderr)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        res = _fixture.run(["next", spec], fx.root)
        self.assertNotIn("Traceback", res.stdout + res.stderr)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        res = _fixture.run(["review", "diff", spec], fx.root)
        self.assertNotIn("Traceback", res.stdout + res.stderr)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        patch = (fx.spec_dir / "runs" / "review" / "diff.patch").read_text(
            encoding="utf-8", errors="replace"
        )
        self.assertIn("src/x.py", patch)

    def test_atomic_writes_keep_the_file_mode(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        tasks_path = fx.spec_dir / "tasks.md"
        tasks_path.chmod(0o640)
        res = _fixture.run(["wave", "claim", spec, "--task", "T001"], fx.root)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(tasks_path.stat().st_mode & 0o777, 0o640)
        umask = os.umask(0)
        os.umask(umask)
        ledger = fx.spec_dir / "runs" / "ledger.jsonl"
        self.assertEqual(ledger.stat().st_mode & 0o777, 0o666 & ~umask)
        self.assertNotEqual(ledger.stat().st_mode & 0o777, 0o600)

    def test_marker_verb_refuses_to_rewrite_a_holder_that_is_not_utf8(self) -> None:
        fx = self._make_repo()
        spec = str(fx.spec_dir)
        _approve_spec(fx.spec_dir)
        self.assertEqual(_fixture.run(["lock", spec], fx.root).returncode, 0)
        tasks_path = fx.spec_dir / "tasks.md"
        with tasks_path.open("ab") as fh:
            fh.write(b"note: caf\xe9\n")
        before = _snapshot(fx.spec_dir)
        ledger = fx.spec_dir / "runs" / "ledger.jsonl"
        rows_before = len(ledger.read_text(encoding="utf-8").splitlines())

        res = _fixture.run(["wave", "claim", spec, "--task", "T001"], fx.root)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("refused: tasks.md", res.stderr)
        self.assertIn("not UTF-8", res.stderr)
        self.assertIn("offset", res.stderr)
        self.assertEqual(_snapshot(fx.spec_dir), before)
        raw = tasks_path.read_bytes()
        # The template's comment names the markers, so check the bytes
        # the rewrite would have touched: the note survives verbatim.
        self.assertIn(b"note: caf\xe9\n", raw)
        self.assertNotIn(b"\xef\xbf\xbd", raw)
        self.assertEqual(
            len(ledger.read_text(encoding="utf-8").splitlines()), rows_before
        )

    def test_review_diff_outside_git_skips(self) -> None:
        fx = self._make_repo()
        plain = Path(tempfile.mkdtemp(prefix="spec-factory-nogit-"))
        self._cleanup.append(plain)
        plain_spec = plain / "demo"
        shutil.copytree(fx.spec_dir, plain_spec)

        res = _fixture.run(["review", "diff", str(plain_spec)], plain)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("SKIPPED", res.stdout)


if __name__ == "__main__":
    unittest.main()
