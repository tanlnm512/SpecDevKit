"""Pins the six role digest grammars, reviewer finding checks,
parse_findings, and the digest_schema.py CLI exit codes against
contracts/run.md § Digests."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import contract  # noqa: E402
import digest_schema  # noqa: E402

VALIDATOR = SCRIPTS / "digest_schema.py"

RESEARCHER = (
    "tools: Read, Grep, Glob\n"
    "digest: sources 4 · questions 3 answered / 1 open · gaps 0"
)
SPEC_WRITER = (
    "tools: Read, Grep, Glob, Bash, Write, Edit\n"
    "digest: tier full · FRs 5 · tasks 4 · TCs 6 · surfaces api, auth "
    "· risk medium · ungrounded none"
)
TEST_WRITER = (
    "tools: Read, Grep, Glob, Bash, Write, Edit\n"
    "digest: TCs 6 · requirement coverage 5/5 · untestable none"
)
BUILDER = (
    "tools: Read, Grep, Glob, Bash, Write, Edit\n"
    "digest: task T001 · status implemented · files 1 "
    "· commit-line (demo) a · deviation none · note none"
)
REVIEWER_CODE = (
    "tools: Read, Grep, Glob\n"
    "digest: lens code · BLOCK 1 · WARN 0 · NIT 0\n"
    "F-code-01 · BLOCK · src/x.py:1 · CODE-01 · function is empty"
)
VALIDATOR_DIGEST = (
    "tools: Read, Grep, Glob\n"
    "digest: verdict APPROVE · gates 4/4 green · blocks 0 "
    "· deviations 0 · reasons none"
)

# (role, variant, valid literal, then (failure_kind, malformed literal,
# expected problem fragment) for missing key, unknown key, wrong order,
# and wrong kind)
ROLE_GRAMMARS = [
    (
        "researcher", None, RESEARCHER,
        ("missing", "digest: sources 4 · questions 3 answered / 1 open",
         "`gaps` missing"),
        ("unknown",
         "digest: extra x · sources 4 · questions 3 answered / 1 open "
         "· gaps 0",
         "unknown segment `extra x` before `sources`"),
        ("order",
         "digest: questions 3 answered / 1 open · sources 4 · gaps 0",
         "unknown segment `questions 3 answered / 1 open` before `sources`"),
        ("kind",
         "digest: sources four · questions 3 answered / 1 open · gaps 0",
         "`sources` expects"),
    ),
    (
        "spec-writer", None, SPEC_WRITER,
        ("missing",
         "digest: tier full · FRs 5 · tasks 4 · TCs 6 · surfaces api, auth "
         "· ungrounded none",
         "`risk` missing"),
        ("unknown",
         "digest: extra x · tier full · FRs 5 · tasks 4 · TCs 6 "
         "· surfaces api, auth · risk medium · ungrounded none",
         "unknown segment `extra x` before `tier`"),
        ("order",
         "digest: FRs 5 · tier full · tasks 4 · TCs 6 · surfaces api, auth "
         "· risk medium · ungrounded none",
         "unknown segment `FRs 5` before `tier`"),
        ("kind",
         "digest: tier full · FRs 5 · tasks 4 · TCs 6 · surfaces api, auth "
         "· risk extreme · ungrounded none",
         "`risk` expects"),
    ),
    (
        "test-writer", None, TEST_WRITER,
        ("missing", "digest: TCs 6 · requirement coverage 5/5",
         "`untestable` missing"),
        ("unknown",
         "digest: extra x · TCs 6 · requirement coverage 5/5 "
         "· untestable none",
         "unknown segment `extra x` before `TCs`"),
        ("order",
         "digest: requirement coverage 5/5 · TCs 6 · untestable none",
         "unknown segment `requirement coverage 5/5` before `TCs`"),
        ("kind",
         "digest: TCs 6 · requirement coverage all · untestable none",
         "`requirement coverage` expects"),
    ),
    (
        "builder", None, BUILDER,
        ("missing",
         "digest: task T001 · status implemented · commit-line (demo) a "
         "· deviation none · note none",
         "`files` missing"),
        ("unknown",
         "digest: extra x · task T001 · status implemented · files 1 "
         "· commit-line (demo) a · deviation none · note none",
         "unknown segment `extra x` before `task`"),
        ("order",
         "digest: status implemented · task T001 · files 1 "
         "· commit-line (demo) a · deviation none · note none",
         "unknown segment `status implemented` before `task`"),
        ("kind",
         "digest: task T1 · status implemented · files 1 "
         "· commit-line (demo) a · deviation none · note none",
         "`task` expects"),
    ),
    (
        "reviewer", "code", REVIEWER_CODE,
        ("missing", "digest: lens code · BLOCK 0 · WARN 0",
         "`NIT` missing"),
        ("unknown", "digest: extra x · lens code · BLOCK 0 · WARN 0 · NIT 0",
         "unknown segment `extra x` before `lens`"),
        ("order", "digest: BLOCK 0 · lens code · WARN 0 · NIT 0",
         "unknown segment `BLOCK 0` before `lens`"),
        ("kind", "digest: lens code · BLOCK one · WARN 0 · NIT 0",
         "`BLOCK` expects"),
    ),
    (
        "validator", None, VALIDATOR_DIGEST,
        ("missing",
         "digest: verdict APPROVE · gates 4/4 green · blocks 0 · reasons none",
         "`deviations` missing"),
        ("unknown",
         "digest: extra x · verdict APPROVE · gates 4/4 green · blocks 0 "
         "· deviations 0 · reasons none",
         "unknown segment `extra x` before `verdict`"),
        ("order",
         "digest: gates 4/4 green · verdict APPROVE · blocks 0 "
         "· deviations 0 · reasons none",
         "unknown segment `gates 4/4 green` before `verdict`"),
        ("kind",
         "digest: verdict SHIP_IT · gates 4/4 green · blocks 0 "
         "· deviations 0 · reasons none",
         "`verdict` expects"),
    ),
]


def run_cli(*args, text: str | None = None):
    return subprocess.run(
        [sys.executable, str(VALIDATOR), "validate", *args],
        input=text, capture_output=True, text=True, timeout=60,
    )


class DigestSchemaTests(unittest.TestCase):
    def test_role_tables_and_verdict_kind_are_the_contract(self):
        self.assertEqual(tuple(digest_schema.GRAMMARS), contract.DIGEST_ROLES)
        self.assertEqual(
            tuple(digest_schema.REQUIRED_TOOLS), contract.DIGEST_ROLES
        )
        self.assertEqual(
            digest_schema.VERDICT.expect, "APPROVE | ESCALATE_HUMAN | REWORK"
        )

    def test_all_six_roles_valid_and_malformed_by_kind(self):
        for role, variant, valid, *malformed in ROLE_GRAMMARS:
            with self.subTest(role=role, variant=variant):
                self.assertEqual(
                    digest_schema.validate(role, variant, valid), [])
                parsed = digest_schema.parse(role, variant, valid)
                self.assertIsNotNone(parsed)
                self.assertEqual(parsed["variant"], variant)
                for kind, literal, expected in malformed:
                    with self.subTest(role=role, kind=kind):
                        problems = digest_schema.validate(
                            role, variant, literal)
                        self.assertIn(expected, " ".join(problems))
                        self.assertIsNone(
                            digest_schema.parse(role, variant, literal))

    def test_missing_digest_line_is_malformed(self):
        text = "tools: Read\nhello there\n"
        problems = digest_schema.validate("builder", None, text)
        self.assertIn("no `digest:` line", " ".join(problems))
        self.assertIsNone(digest_schema.parse("builder", None, text))

        proc = run_cli("builder", text=text)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("no `digest:` line", proc.stdout)

    def test_reviewer_count_mismatch_is_malformed(self):
        text = (
            "tools: Read, Grep, Glob\n"
            "digest: lens code · BLOCK 1 · WARN 0 · NIT 0\n"
        )
        problems = digest_schema.validate("reviewer", "code", text)
        self.assertTrue(problems)
        self.assertIn("`BLOCK` counts 1", " ".join(problems))
        self.assertIsNone(digest_schema.parse("reviewer", "code", text))

        proc = run_cli("reviewer", "code", text=text)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)

    def test_reviewer_finding_wrong_lens_is_malformed(self):
        text = (
            "tools: Read, Grep, Glob\n"
            "digest: lens code · BLOCK 1 · WARN 0 · NIT 0\n"
            "F-security-01 · BLOCK · src/x.py:1 · SEC-01 · missing auth check\n"
        )
        problems = digest_schema.validate("reviewer", "code", text)
        self.assertIn("does not carry lens code", " ".join(problems))
        self.assertIsNone(digest_schema.parse("reviewer", "code", text))

        proc = run_cli("reviewer", "code", text=text)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)

    def test_reviewer_with_evidence_section_stays_valid(self):
        text = (
            REVIEWER_CODE
            + "\n\n## Evidence\n"
            + "Inspected src/x.py:1; body contains only pass.\n"
        )
        self.assertEqual(digest_schema.validate("reviewer", "code", text), [])
        parsed = digest_schema.parse("reviewer", "code", text)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["BLOCK"], "1")

        proc = run_cli("reviewer", "code", text=text)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.strip(), "valid: reviewer code")

    def test_parse_findings_extracts_finding_fields(self):
        findings = digest_schema.parse_findings(REVIEWER_CODE, "code")
        self.assertEqual(
            findings,
            [{
                "id": "F-code-01",
                "level": "BLOCK",
                "path": "src/x.py",
                "line": "1",
                "rule": "CODE-01",
                "what": "function is empty",
                "line_text": (
                    "F-code-01 · BLOCK · src/x.py:1 · CODE-01 "
                    "· function is empty"
                ),
            }],
        )

    def test_cli_valid_file_and_exit_codes(self):
        for role, variant, valid, first, *_ in ROLE_GRAMMARS:
            cli_args = (role, variant) if variant else (role,)
            label = f"{role} {variant}" if variant else role
            with self.subTest(role=role):
                ok = run_cli(*cli_args, text=valid)
                self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
                self.assertEqual(ok.stdout.strip(), f"valid: {label}")

                bad = run_cli(*cli_args, text=first[1])
                self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
                self.assertIn("malformed:", bad.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "builder.digest.md"
            path.write_text(BUILDER, encoding="utf-8")
            proc = run_cli("builder", str(path))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(proc.stdout.strip(), "valid: builder")

    def test_cli_require_tools_and_unknown_role(self):
        short_builder = (
            "tools: Read\n"
            "digest: task T001 · status implemented · files 1 "
            "· commit-line (demo) a · deviation none · note none"
        )
        short = run_cli("builder", "--require-tools", text=short_builder)
        self.assertEqual(short.returncode, 3, short.stdout + short.stderr)
        self.assertIn("capability handshake failed", short.stdout)

        full = run_cli("builder", "--require-tools", text=BUILDER)
        self.assertEqual(full.returncode, 0, full.stdout + full.stderr)

        unknown = run_cli("unknown-role", text=BUILDER)
        self.assertEqual(unknown.returncode, 2, unknown.stdout + unknown.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
